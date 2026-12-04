"""Screening: download open-access papers from PubMed Central and run the checker.

Usage: python screen_pmc.py OUTDIR [YEARS]     (YEARS like 2023:2024; default 2025:2026)
Writes OUTDIR/stats.csv (every extracted result) and OUTDIR/flags.csv (results reported as
significant that recompute to p >= .10, after automatic exclusions). Flags are candidates only:
every one needs reading in context before anything is concluded.
"""
import glob
import os
import re
import sys
import time

import pandas as pd
import requests
from lxml import etree

from checker import scan

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
BASE = '"osf.io"[All Fields] AND open access[filter] AND 2025:2026[pdat]'
PSY = '(psychology[All Fields] OR psychological[All Fields]) AND participants[All Fields]'
QUERIES = {
    "Front Psychol": f'{BASE} AND "Front Psychol"[journal]',
    "BMC Psychol": f'{BASE} AND "BMC Psychol"[journal]',
    "PLoS One": f'{BASE} AND "PLoS One"[journal] AND {PSY}',
    "Sci Rep": f'{BASE} AND "Sci Rep"[journal] AND {PSY}',
    "R Soc Open Sci": f'{BASE} AND "R Soc Open Sci"[journal] AND {PSY}',
}
# Context words near a result that usually mean the p is legitimately different from the plain test
CORRECTION = re.compile(r'Greenhouse|Huynh|sphericity|Bonferroni|Holm|Šidák|Sidak|FDR|false discovery|adjusted|'
                        r'corrected|correction|Tukey|Benjamini|Welch|bootstrap|permutation|Satterthwaite|Kenward|'
                        r'robust standard|PERMANOVA|adonis|permutational', re.I)
EQUIVALENCE = re.compile(r'equivalence|TOST|two one-sided|non-?inferiority', re.I)
META = re.compile(r'meta-analy', re.I)  # pooled effects use k studies as df; skip these papers
ONE_TAILED = re.compile(r'one[- ]?(tailed|sided)|1-tailed|directional (test|hypothes)', re.I)


def download(cache):
    os.makedirs(cache, exist_ok=True)
    ids = set()
    for q in QUERIES.values():
        r = requests.get(EUTILS + "esearch.fcgi", params=dict(db="pmc", term=q, retmode="json", retmax=5000), timeout=60)
        ids.update(r.json()["esearchresult"]["idlist"])
        time.sleep(0.4)
    ids = sorted(ids)
    for k in range(0, len(ids), 40):
        fn = os.path.join(cache, f"batch_{k:05d}.xml")
        if os.path.exists(fn) and os.path.getsize(fn) > 1000:
            continue
        for attempt in range(6):  # NCBI allows ~3 requests/s without an API key; back off on 429/5xx
            r = requests.get(EUTILS + "efetch.fcgi", params=dict(db="pmc", id=",".join(ids[k:k + 40]), retmode="xml"), timeout=60)
            if r.status_code == 200:
                break
            time.sleep(2 ** attempt)
        r.raise_for_status()
        open(fn, "wb").write(r.content)
        time.sleep(0.5)
    return len(ids)


def text_of(el):
    return " ".join(" ".join(el.itertext()).split()) if el is not None else ""


def screen(cache):
    rows = []
    for fn in sorted(glob.glob(os.path.join(cache, "batch_*.xml"))):
        tree = etree.parse(fn, etree.XMLParser(huge_tree=True, recover=True))
        for art in tree.getroot().iter("article"):
            meta = art.find(".//article-meta")
            ids = {a.get("pub-id-type"): a.text for a in meta.findall("article-id")}
            body = text_of(art.find("body")).replace(" ", " ").replace(" ", " ")
            title = text_of(meta.find(".//article-title"))
            if META.search(title):
                continue
            one = bool(ONE_TAILED.search(body))
            for r in scan(body):
                ctx = body[max(0, r['pos'] - 300): r['pos'] + len(r['match']) + 150]
                r.update(pmc=ids.get("pmc") or ids.get("pmcid"), doi=ids.get("doi"),
                         journal=text_of(art.find(".//journal-title")), title=title,
                         mentions_onetail=one, near_correction=bool(CORRECTION.search(ctx)),
                         near_equivalence=bool(EQUIVALENCE.search(ctx)), context=ctx)
                rows.append(r)
    S = pd.DataFrame(rows)
    S = S[~((S.kind == 'chi') & (S.df1 >= 20))]  # chi2 with many df here is almost always a CFA fit index
    flags = S[S.decision & ~S.onetail_explains & ~S.mentions_onetail & ~S.near_correction & ~S.near_equivalence
              & (S.cmp != '>') & (S.p_rep <= 0.05) & (S.p_comp >= 0.10)]
    return S, flags


if __name__ == "__main__":
    out = sys.argv[1]
    years = sys.argv[2] if len(sys.argv) > 2 else "2025:2026"   # round 2 used 2023:2024
    QUERIES = {k: v.replace("2025:2026[pdat]", f"{years}[pdat]") for k, v in QUERIES.items()}
    cache = os.path.join(out, "pmc_xml")
    print("papers:", download(cache))
    S, flags = screen(cache)
    S.drop(columns=["context"]).to_csv(os.path.join(out, "stats.csv"), index=False)
    flags.to_csv(os.path.join(out, "flags.csv"), index=False)
    print(f"results: {len(S)} in {S.pmc.nunique()} papers; inconsistent: {(~S.consistent).sum()}; "
          f"flags: {len(flags)} in {flags.pmc.nunique()} papers")

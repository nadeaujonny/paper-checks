"""Screen PMC full-text XML for percentages that cannot come from their own count and denominator.

Usage: python pct_screen.py XML_DIR [XML_DIR ...] OUTDIR
Reads the abstract and the body text (tables are left out, because cell text runs together).
Writes OUTDIR/pct_results.csv (every extracted proportion) and OUTDIR/pct_flags.csv (large
mismatches, at least 1 percentage point and two units of the last printed digit, outside
weighted/imputed/adjusted contexts and outside papers that use survey or sampling weights). Flags are candidates only: each needs reading in context.
"""
import glob
import os
import sys

import pandas as pd
from lxml import etree

from ci_screen import REVIEW
from pct_checker import scan_pct
from screen_pmc import META, text_of

import re
# papers whose percentages are survey-weighted: the printed count and denominator are unweighted
WEIGHTED_PAPER = re.compile(r'weighted (?:percent|proportion|prevalence|estimate)|(?:survey|sampling|sample|population|inverse[- ]probability) weights?\b|complex survey|NHANES|BRFSS|National Health Interview Survey|latent class|trajector(?:y|ies) group', re.I)


def _text_without_tables(el):
    if el is None:
        return ""
    el = etree.fromstring(etree.tostring(el))
    for t in el.xpath(".//table-wrap|.//table|.//fig|.//ref-list|.//supplementary-material"):
        t.getparent().remove(t)
    return text_of(el).replace(" ", " ").replace(" ", " ")


def screen_pct(dirs):
    rows = []
    for d in dirs:
        for fn in sorted(glob.glob(os.path.join(d, "batch_*.xml"))):
            tree = etree.parse(fn, etree.XMLParser(huge_tree=True, recover=True))
            for art in tree.getroot().iter("article"):
                meta = art.find(".//article-meta")
                title = text_of(meta.find(".//article-title"))
                if META.search(title) or REVIEW.search(title):
                    continue
                ids = {a.get("pub-id-type"): a.text for a in meta.findall("article-id")}
                weighted = bool(WEIGHTED_PAPER.search(text_of(art.find("body"))))
                for part, el in (("abstract", meta.find("abstract")), ("body", art.find("body"))):
                    txt = _text_without_tables(el)
                    for r in scan_pct(txt):
                        r.update(part=part, weighted_paper=weighted, pmc=ids.get("pmc") or ids.get("pmcid"), doi=ids.get("doi"),
                                 title=title, journal=text_of(art.find(".//journal-title")),
                                 context=txt[max(0, r['pos'] - 300): r['pos'] + len(r['match']) + 150])
                        rows.append(r)
    R = pd.DataFrame(rows)
    flags = R[~R.consistent & R.big & ~R.excluded_context & ~R.weighted_paper] if len(R) else R
    return R, flags


if __name__ == "__main__":
    *dirs, out = sys.argv[1:]
    R, flags = screen_pct(dirs)
    os.makedirs(out, exist_ok=True)
    R.drop(columns=["context"]).to_csv(os.path.join(out, "pct_results.csv"), index=False)
    flags.to_csv(os.path.join(out, "pct_flags.csv"), index=False)
    print(f"proportions: {len(R)} in {R.pmc.nunique()} papers; inconsistent: {(~R.consistent).sum()}; "
          f"large flags: {len(flags)} in {flags.pmc.nunique()} papers")

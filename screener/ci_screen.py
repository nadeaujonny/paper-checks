"""Screen PMC full-text XML for reported p-values that contradict their own 95% confidence intervals.

Usage: python ci_screen.py XML_DIR [XML_DIR ...] OUTDIR
XML_DIR holds batch_*.xml files as written by screen_pmc.download(). Writes OUTDIR/ci_results.csv
(every extracted estimate) and OUTDIR/ci_flags.csv (conflicts after exclusions). Flags are
candidates only: each needs reading in context.
"""
import glob
import os
import sys

import pandas as pd
from lxml import etree

from ci_checker import scan_ci
import re

from screen_pmc import META, text_of

REVIEW = re.compile(r'systematic review|scoping review|umbrella review|narrative review|a review', re.I)  # reviews quote other papers' numbers


def screen_ci(dirs):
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
                body = text_of(art.find("body")).replace(" ", " ").replace(" ", " ")
                for r in scan_ci(body):
                    r.update(pmc=ids.get("pmc") or ids.get("pmcid"), doi=ids.get("doi"), title=title,
                             journal=text_of(art.find(".//journal-title")),
                             context=body[max(0, r['pos'] - 300): r['pos'] + len(r['match']) + 150])
                    rows.append(r)
    R = pd.DataFrame(rows)
    flags = R[R.conflict & ~R.excluded_context] if len(R) else R
    return R, flags


if __name__ == "__main__":
    *dirs, out = sys.argv[1:]
    R, flags = screen_ci(dirs)
    os.makedirs(out, exist_ok=True)
    R.drop(columns=["context"]).to_csv(os.path.join(out, "ci_results.csv"), index=False)
    flags.to_csv(os.path.join(out, "ci_flags.csv"), index=False)
    print(f"estimates with CI and p: {len(R)} in {R.pmc.nunique()} papers; conflicts: {len(flags)} in {flags.pmc.nunique()} papers")

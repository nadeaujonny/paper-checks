# Paper checks

Checking published research against its own numbers and its own data.

Peer review rarely re-runs the arithmetic. This project screens published papers automatically for reported statistics that do not match their own p-values, reads every flag by hand, and then re-analyses the authors' posted data where a headline claim may be affected. Each checked paper gets a short, neutral note: what reproduces, what does not, and what cannot be settled from outside.

By Jonny Nadeau, working with Claude (Anthropic). Nothing here accuses anyone of misconduct: almost every inconsistency found so far is a reporting slip, and the authors are contacted before any note is treated as final.

## Round 1 (December 2026): 3,216 psychology papers

**Pool.** Every open-access paper from 2025–26 in PubMed Central that links to the Open Science Framework, from *Frontiers in Psychology*, *BMC Psychology*, and the psychology papers in *PLOS One*, *Scientific Reports* and *Royal Society Open Science*. These journals require data sharing but do not re-run authors' analyses before publication.

**Method.** [`screener/checker.py`](screener/checker.py) extracts every APA-style result (t, F, r, χ², z with its p-value) from the full text and recomputes the p-value, allowing for rounding of both the statistic and the p. A result is flagged when it is reported as significant but recomputes to p ≥ .10. Results are skipped where the text near them mentions one-tailed tests, corrections (Greenhouse–Geisser, Bonferroni, …), equivalence tests or similar; χ² values with many degrees of freedom (fit indices) and p-values in scientific notation are skipped too. The checker is tested on hand-built cases with known answers ([`screener/test_checker.py`](screener/test_checker.py)). The same idea underlies the statcheck R package (Nuijten et al.); this is an independent Python implementation.

**Numbers** ([`round1/by_journal.csv`](round1/by_journal.csv)):

| Journal | Results extracted | Papers | Inconsistent with own p | Share |
|---|---|---|---|---|
| Scientific Reports | 7,135 | 514 | 842 | 11.8% |
| PLOS One | 6,352 | 478 | 703 | 11.1% |
| Frontiers in Psychology | 4,028 | 327 | 418 | 10.4% |
| BMC Psychology | 1,144 | 91 | 104 | 9.1% |
| Royal Society Open Science | 401 | 32 | 31 | 7.7% |
| **All** | **19,060** | **1,442** | **2,098** | **11.0%** |

Most inconsistencies are small (a p-value off in the last digit). The serious kind, "reported significant but recomputes to p ≥ .10", came to 64 results in 35 papers.

**Reading the 35 papers by hand** changed the picture a lot:
- Most were harmless slips: the statistic column copied from the standard error or coefficient, degrees of freedom swapped, or a p-value typo in a sentence that concludes "not significant" anyway. In each case the paper's other numbers (effect size, confidence interval) supported its conclusion.
- One that looked real was a false alarm: the authors' own posted R output showed the reported p was right and the degrees of freedom in the text were a typo.
- Two touched a claim in the abstract. One of them has public data and is written up below. The other's data is on a private OSF project, despite a statement that it would be public on publication, so it could not be checked.

The paper-by-paper flag list is not published here: most flags are minor typos, and listing papers by name for typos helps nobody.

## Papers checked

| Paper | Outcome |
|---|---|
| [Startle, fNIRS and thermal imaging](startle-fnirs-2025/NOTES.md) — *Sci Rep* 2025 | Main behavioural results reproduce exactly from the posted data. The exploratory trait-anxiety results quoted in the abstract are internally inconsistent; their F-values give p = .06–.14 and they do not meet the paper's own α = .007. |

## Reproduce

```
pip install pandas scipy lxml requests pytest
cd screener
python -m pytest test_checker.py
python screen_pmc.py OUTDIR        # downloads ~530 MB of full text from NCBI E-utilities
```

## Lessons so far

- A flag is not a finding. Check it against the paper's other numbers (effect sizes, intervals, power) and the authors' own code output before concluding anything.
- Journals that re-run code before publishing (AJPS, JOP, the AEA journals) mostly pass plain reproduction checks, as a 2026 study of 384 political science papers found (Xu & Yang, arXiv 2602.16733). Inconsistencies concentrate where nobody re-runs anything.

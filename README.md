# Paper checks

Checking published research against its own numbers and its own data.

Peer review rarely re-runs the arithmetic. This project screens published papers automatically for reported statistics that do not match their own p-values, reads every flag by hand, and then re-analyses the authors' posted data where a headline claim may be affected. Each checked paper gets a short, neutral note: what reproduces, what does not, and what cannot be settled from outside.

By Jonny Nadeau, working with Claude (Anthropic). Nothing here accuses anyone of misconduct: almost every inconsistency found so far is a reporting slip, and the authors are contacted before any note is treated as final.

## Screening (December 2026): 6,338 psychology papers

**Pool.** Every open-access paper from 2023–26 in PubMed Central that links to the Open Science Framework, from *Frontiers in Psychology*, *BMC Psychology*, and the psychology papers in *PLOS One*, *Scientific Reports* and *Royal Society Open Science*: 3,216 papers from 2025–26 (round 1) and 3,122 from 2023–24 (round 2). These journals require data sharing but do not re-run authors' analyses before publication.

**Method.** [`screener/checker.py`](screener/checker.py) extracts every APA-style result (t, F, r, χ², z with its p-value) from the full text and recomputes the p-value, allowing for rounding of both the statistic and the p. A result is flagged when it is reported as significant but recomputes to p ≥ .10. Skipped automatically: results near mentions of one-tailed tests, corrections (Greenhouse–Geisser, Bonferroni, …), equivalence tests or permutation tests (PERMANOVA); χ² fit indices; p-values in scientific notation; and meta-analyses, whose pooled effects use the number of studies as degrees of freedom. The checker is tested on hand-built cases with known answers ([`screener/test_checker.py`](screener/test_checker.py)). The same idea underlies the statcheck R package (Nuijten et al.); this is an independent Python implementation.

**Numbers** ([`screening/by_journal_both_rounds.csv`](screening/by_journal_both_rounds.csv)):

| Journal | Results extracted | Papers | Inconsistent with own p | Share |
|---|---|---|---|---|
| Scientific Reports | 15,007 | 1,022 | 1,763 | 11.7% |
| PLOS One | 13,883 | 1,022 | 1,521 | 11.0% |
| Frontiers in Psychology | 8,258 | 665 | 818 | 9.9% |
| BMC Psychology | 1,442 | 125 | 129 | 8.9% |
| Royal Society Open Science | 616 | 62 | 49 | 8.0% |
| **All** | **39,206** | **2,896** | **4,280** | **10.9%** |

The rate is the same in both rounds (10.8% in 2025–26, 11.0% in 2023–24) and close to the roughly 10% statcheck found across about 258,000 p-values in psychology journals (Nuijten et al., 2016). Most inconsistencies are small (a p-value off in the last digit). The serious kind, "reported significant but recomputes to p ≥ .10", came to 58 results in 32 papers (round 1) and 50 in 38 papers (round 2).

**Reading the flags by hand** changed the picture a lot:
- Most were harmless slips: the statistic column copied from the standard error or coefficient, degrees of freedom swapped, or a p-value typo in a sentence that concludes "not significant" anyway. In each case the paper's other numbers (effect size, confidence interval, Bayes factor) supported its conclusion.
- One that looked real was a false alarm: the authors' own posted R output showed the reported p was right and the degrees of freedom in the text were a typo.
- Three touched a reported finding. One has public data and is written up below. One trial's data is on a private OSF project, despite a statement that it would be public on publication. One exploratory biomarker result cannot be checked because the data cannot be shared under Swedish law.
- One more had public data and code and was re-run: it reproduces fully, and the flag turned out to be a row copied from the wrong line of an output table (below).

The paper-by-paper flag list is not published here: most flags are minor typos, and listing papers by name for typos helps nobody.

## Round 3 (December 2026): 6,943 sports and exercise science papers

Every open-access 2024–26 paper in PubMed Central from *Frontiers in Sports and Active Living*, *Sports*, *Journal of Functional Morphology and Kinesiology*, *BMC Sports Science, Medicine and Rehabilitation*, *Journal of Human Kinetics* and *Biology of Sport* ([`screening/by_journal_round3_sports.csv`](screening/by_journal_round3_sports.csv)).

- **Most of these papers cannot be checked this way at all.** Only 952 of 6,943 (13.7%) report even one test statistic with its degrees of freedom; the rest give bare p-values. In the psychology rounds the figure was 2,896 of 6,338 (45.7%). The psychology pool was restricted to papers that share data on OSF, which probably favours careful reporters, so this is not a clean field-to-field comparison, but the gap is large.
- **Where statistics are reported, the error rate is the same:** 941 of 8,523 results (11.0%) are inconsistent with their own p-value, ranging from 7.1% (*Biology of Sport*) to 13.5% (*Sports*).
- **35 serious flags in 18 papers.** Read by hand: most are the usual slips, plus a few new kinds (a t-value left as the placeholder "0.00", an effect size d_z read as a z-test). Two papers' significance claims are contradicted by their own F-values and effect sizes; both make data available only on request, and the authors are being asked before anything is written up by name.

## A second check: p-values versus confidence intervals (December 2026)

[`screener/ci_checker.py`](screener/ci_checker.py) finds estimates reported with a 95% confidence interval and a p-value, such as "OR = 1.20, 95% CI 0.80–1.80, p = .01". A Wald-type interval excludes the null value (1 for ratios, 0 for differences) exactly when p < .05, so the two can be compared directly. The checker recomputes an approximate p from the interval (log scale for ratios), allowing for rounding of every printed number, and flags only clear conflicts: reported significant while the interval clearly contains the null (recomputed p ≥ .10), or the reverse (recomputed p ≤ .01). It skips p-values for trends, interactions, subgroup or between-group comparisons and noninferiority tests, coefficients that turn out to be on the ratio scale, and review articles. Tests: [`screener/test_ci_checker.py`](screener/test_ci_checker.py). Run with [`screener/ci_screen.py`](screener/ci_screen.py).

Results ([`screening/ci_check_summary.csv`](screening/ci_check_summary.csv)), including a new medical pool of 9,576 open-access 2025–26 papers from *JAMA Network Open*, *PLOS Medicine* and *BMJ Open*:

| Pool | Papers | Estimates with CI and p | Papers with estimates | Conflicts |
|---|---|---|---|---|
| Psychology (rounds 1–2) | 6,338 | 1,379 | 173 | 0 |
| Sports and exercise science (round 3) | 6,943 | 912 | 205 | 4 in 3 papers |
| Medicine (round 4) | 9,576 | 7,919 | 1,283 | 4 in 4 papers |
| Medicine (round 5) | 13,304 | 10,085 | 1,652 | 13 in 13 papers |
| **Total** | **36,161** | **20,295** | **3,313** | **21 in 20 papers** |

This check is far more precise than the p-value screen: 8 conflicts in 10,210 estimates. Read by hand, two are typos in the interval (a lower bound printed as 0.17 where the estimate and p imply 1.17), one is a p-value typo in a sentence that concludes "not significant", one is a p-value copied from the next estimate, and two are p-values that belong to a comparison or to another study quoted in the text. Two are real: a significance claim contradicted by the estimate's own interval, in one medical and one sports paper. Both sets of authors have been asked about them.

**Round 5** added 13,304 open-access medical papers: *JAMA Network Open* 2023–24, *BMJ Open* 2024, *BMC Medicine*, *eClinicalMedicine* and *Lancet Regional Health – Americas* 2024–26, and *PLOS Medicine* 2023–24. The first pass flagged 20 estimates; reading them led to three checker fixes (p-values written as "1.6E − 05", estimates labelled "log OR", and noninferiority-margin and MR-Egger p-values), which removed 7 false alarms and changed nothing in rounds 1–4. Of the 13 that remain:

- 4 are typos in the interval itself ("0.31–0663", "CI .10 to 1.34", "0.20 to 75").
- 3 are p-value typos where the text otherwise reads as intended (e.g. OR 2.41, 95% CI 1.25–4.66, p = 0.091, almost certainly 0.0091).
- 3 are p-values that belong to another comparison or to a trial quoted in the text.
- 1 pairs a χ² test's p-value with an odds ratio from a different model, so the two disagree without either being wrong.
- 2 look real: a risk factor reported as significant in the abstract (p = 0.001) whose own adjusted odds ratio interval runs from 0.67 to 2.59, and a brain–socioeconomic-status association reported as P = .03 with an interval of −0.16 to 0.50. The authors will be asked before either is written up by name.

Across all five rounds: 21 conflicts in 20,295 estimates (about 1 in 1,000), of which 4 look like real errors in what a paper concludes.

## A third check: counts versus percentages (December 2026)

[`screener/pct_checker.py`](screener/pct_checker.py) finds proportions printed with their count and denominator, such as "34/120 (28.3%)", "28.3% (34/120)" or "34 of 120 [28.3%]", and checks that the percentage can come from the count and denominator under ordinary rounding or truncation. It reads abstracts and main text, not tables. It skips weighted, imputed, adjusted and model-based percentages, papers that use survey or sampling weights, thresholds and changes ("less than 4% (3/420)"), rates per 1,000 or 100,000, and dates such as 12/2020. Tests: [`screener/test_pct_checker.py`](screener/test_pct_checker.py). Run with [`screener/pct_screen.py`](screener/pct_screen.py). Results: [`screening/pct_check_summary.csv`](screening/pct_check_summary.csv).

| Pool | Proportions | Papers | Not reproducible | Off by ≥1 point (flags) |
|---|---|---|---|---|
| Psychology (rounds 1–2) | 585 | 156 | 32 (5.5%) | 7 in 7 papers |
| Sports and exercise science (round 3) | 408 | 110 | 27 (6.6%) | 7 in 6 papers |
| Medicine (round 4) | 8,786 | 1,278 | 343 (3.9%) | 87 in 65 papers |
| Medicine (round 5) | 14,613 | 1,999 | 732 (5.0%) | 183 in 131 papers |
| **Total** | **24,392** | **3,543** | **1,134 (4.6%)** | **284 in 209 papers** |

The first pass flagged 486. Reading the flags found three more kinds of false alarm, each now handled and tested: the Lancet-style decimal point ("21·1%" read as "1%"), thresholds such as "scores < 50% (8/10)", and survey-weighted percentages. In a random sample of 25 of the remaining body-text flags, about 18 are plain typos (a count, denominator or percentage mistyped, e.g. "5% (1/4)", "45.5% (29/44)" where 20/44 = 45.5%), about 5 are percentages of a different total or model-based estimates, and 2 are unclear. So roughly 1 in 100 printed count–percentage pairs has a mismatch of at least a percentage point, most of them copying slips.

These typos rarely change a conclusion: usually the percentage agrees with the paper's other numbers (its confidence interval or odds ratio) and the count is what was mistyped. None has been raised with authors.

## Papers checked

| Paper | Outcome |
|---|---|
| [Startle, fNIRS and thermal imaging](startle-fnirs-2025/NOTES.md) — *Sci Rep* 2025 | Main behavioural results reproduce exactly from the posted data. The exploratory trait-anxiety results quoted in the abstract are internally inconsistent; their F-values give p = .06–.14 and they do not meet the paper's own α = .007. |
| [Parental coping intervention RCT](parenting-rct-2026/NOTES.md) — *Sci Rep* 2026 | Printed F did not match its p. **The authors confirmed a typo**, made their data public the same day and are requesting a correction. Re-analysis of their data: the stress effect holds under four different analyses (p = .003 to .013). |
| [Peak alpha frequency in 6-month-olds](infant-paf-2024/NOTES.md) — *Sci Rep* 2024 | Reproduces exactly from the authors' data and R script. The flagged statistic was copied from the neighbouring row of the ANOVA table; the reported p-value and every conclusion are correct. |

## Reproduce

```
pip install pandas scipy lxml requests pytest
cd screener
python -m pytest test_checker.py test_ci_checker.py
python screen_pmc.py OUT1                 # round 1, 2025-26; downloads ~530 MB from NCBI E-utilities
python screen_pmc.py OUT2 2023:2024       # round 2
# round 3 used the same code with the sports journals listed above in QUERIES
python ci_screen.py OUT1/pmc_xml OUT2/pmc_xml OUTCI   # confidence-interval check on downloaded pools
```

## Lessons so far

- A flag is not a finding. Check it against the paper's other numbers (effect sizes, intervals, power) and the authors' own code output before concluding anything.
- Journals that re-run code before publishing (AJPS, JOP, the AEA journals) mostly pass plain reproduction checks, as a 2026 study of 384 political science papers found (Xu & Yang, arXiv 2602.16733). Inconsistencies concentrate where nobody re-runs anything.

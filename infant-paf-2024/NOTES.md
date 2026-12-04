# Peak alpha frequency and visual attention in 6-month-olds (Scientific Reports, 2024)

**Paper:** "Peak alpha frequency is linked to visual temporal attention in 6-month-olds", *Scientific Reports* 14 (2024), doi [10.1038/s41598-024-79129-0](https://doi.org/10.1038/s41598-024-79129-0).
**Data and code:** the authors' OSF project [cx7hb](https://osf.io/cx7hb/): `DB.xlsx` (2,195 trials, 111 infant IDs) and `Analyses_Script.R`.
**Checked:** 2026-12-03, by Jonny Nadeau with Claude. Flagged by the round-2 screen in this repo.

## Summary

**Reproduces. The flag was a transcription slip, not an error in the finding.**

The screen flagged "PAF x Condition interaction, F(1, 1252.06) = 0.45, p = .026" in the paper's additional analysis: Condition has three levels, so the interaction should have 2 numerator degrees of freedom, and F = 0.45 on (1, 1252) gives p = .50. Re-running the authors' own model on their data shows that the p-value is right and the F and degrees of freedom were copied from the neighbouring row of R's ANOVA table (trial number × PAF).

## Main model: `SaccadicLatency ~ PAF * Condition + (1|ID)` (lme4 / lmerTest, Satterthwaite)

| Effect | Paper | Re-computed |
|---|---|---|
| Condition | F(2, 1251.6) = 3.81, p = .022 | F(2, 1251.60) = 3.81, p = .0225 |
| PAF × Condition | F(2, 1251.31) = 3.95, p = .019 | F(2, 1251.31) = 3.95, p = .0195 |

## Additional model: `SaccadicLatency ~ Condition * trial_number * PAF + (1|ID)`

| Effect | Paper | Re-computed |
|---|---|---|
| Condition | F(2, 1247.47) = 3.06, p = .047 | F(2, 1247.47) = 3.06, p = .047 |
| PAF × Condition | **F(1, 1252.06) = 0.45**, p = .026 | **F(2, 1247.27) = 3.66**, p = .026 |
| trial × PAF (not reported as significant) | — | F(1, 1252.06) = 0.45, p = .503 |
| Condition × trial × PAF | F(2, 1246.56) = 2.31, p = .099 | F(2, 1246.56) = 2.31, p = .099 |

The printed "F(1, 1252.06) = 0.45" matches the trial × PAF row exactly, so the interaction's statistic was taken from the wrong line while its p-value was taken from the right one. Every conclusion in the paper stands.

## Reproduce

```
Rscript reproduce.R path/to/DB.xlsx     # needs readxl, lme4, lmerTest
```
Output of the run used for this note: [`output.txt`](output.txt). The data is not redistributed here; download it from OSF.

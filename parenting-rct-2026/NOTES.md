# Parental coping intervention RCT (Scientific Reports, 2026)

**Paper:** "Effectiveness of the coping and parental competence intervention on mental well-being in parents of preschool children with special educational needs: A randomized controlled trial", *Scientific Reports* (2026), doi [10.1038/s41598-026-40244-9](https://doi.org/10.1038/s41598-026-40244-9).
**Checked:** 2026-12-03 to 2026-12-04, by Jonny Nadeau with Claude. Flagged by the round-1 screen in this repo.
**Data:** [`CPC_Early_dataset.xlsx`](https://osf.io/y5dnu/) (OSF y5dnu, made public by the authors on 2026-12-04): 83 parents (44 intervention, 39 control), DASS-21 and PSOC at three time points; stress missing for 9 parents at T2 and 17 at T3.

## What was flagged

The group-by-time interaction for parental stress, one of the improvements reported in the abstract, was printed as **F(2, 162) = 2.162, p = 0.026**. An F of 2.162 on (2, 162) degrees of freedom gives p = .118, so the printed F and p could not both be right. The paper's data statement said the data would be public on OSF on publication, but the project was private, so the analysis could not be re-run.

## Authors' response (2026-12-04)

The corresponding author replied the next day, after going back to the raw data:

- **The F-value was a typo.** The correct pooled value is F(2, 162) = 3.24 (3.2404); the p-value of .026 was right.
- **Why F and p still don't match exactly:** the analysis used 5 multiply imputed datasets; the reported F is the average F across imputations and the reported p is the median p across imputations, so they are not computed from one F-distribution.
- **Follow-up:** the authors said they will make the OSF data public and contact the journal about a correction that includes this pooling explanation.

## Re-analysis from the authors' data (2026-12-04)

Script: [`reanalysis.R`](reanalysis.R); output: [`output.txt`](output.txt). The 2 (group) × 3 (time) repeated-measures ANOVA on DASS stress was run four ways:

| Method | Group × time F | p |
|---|---|---|
| Complete cases (n = 63) | F(2, 122) = 5.86 | .004 |
| Authors' procedure: 5 imputations (PMM), mean F and median p, repeated over 20 random seeds | median 5.95 (range 4.61–7.89) | median .003 (range .0003–.012; all 20 below .05) |
| Standard pooling: 50 imputations, D2 rule (Li et al., 1991) | D2 = 4.34 | .013 |
| Linear mixed model on the observed data, no imputation | F(2, 140) = 5.25 | .006 |

- **The stress finding holds under every method**, and is somewhat stronger than published (F = 3.24, p = .026). The paper does not fully specify its imputation model, which probably explains the difference; my imputation model used group and all outcome scores at all three time points.
- The authors' pooling (mean F, median p) is not the standard rule, but here it does not change the conclusion: the D2-pooled result is also significant.
- **Outcome: a reporting typo, confirmed and being corrected by the authors; the finding itself is robust.**

## Status

- 2026-12-04: authors confirmed the typo, made the data public the same day, and are requesting a correction. Re-analysis done (above). This note will be updated when the correction appears.

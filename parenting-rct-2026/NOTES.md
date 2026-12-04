# Parental coping intervention RCT (Scientific Reports, 2026)

**Paper:** "Effectiveness of the coping and parental competence intervention on mental well-being in parents of preschool children with special educational needs: A randomized controlled trial", *Scientific Reports* (2026), doi [10.1038/s41598-026-40244-9](https://doi.org/10.1038/s41598-026-40244-9).
**Checked:** 2026-12-03, by Jonny Nadeau with Claude. Flagged by the round-1 screen in this repo.

## What was flagged

The group-by-time interaction for parental stress, one of the improvements reported in the abstract, was printed as **F(2, 162) = 2.162, p = 0.026**. An F of 2.162 on (2, 162) degrees of freedom gives p = .118, so the printed F and p could not both be right. The paper's data statement said the data would be public on OSF on publication, but the project was private, so the analysis could not be re-run.

## Authors' response (2026-12-04)

The corresponding author replied the next day, after going back to the raw data:

- **The F-value was a typo.** The correct pooled value is F(2, 162) = 3.24 (3.2404); the p-value of .026 was right.
- **Why F and p still don't match exactly:** the analysis used 5 multiply imputed datasets; the reported F is the average F across imputations and the reported p is the median p across imputations, so they are not computed from one F-distribution.
- **Follow-up:** the authors said they will make the OSF data public and contact the journal about a correction that includes this pooling explanation.

## Assessment

- With the corrected F, the stress result stands: F(2, 162) = 3.24 gives p = .042, still below .05.
- Averaging F-values and taking a median p across imputations is not the standard way to pool test statistics after multiple imputation (Rubin's rules, or the D1/D2/D3 pooled tests, are). The authors' clarification in the correction will make the method transparent; a re-analysis with standard pooling would be the natural check once the data are public.
- **Outcome: a typo, confirmed by the authors, with a correction on the way. The paper's conclusion holds.**

## Status

- 2026-12-04: authors confirmed, correction to be requested by the authors. This note will be updated when the data are public and when the correction appears.

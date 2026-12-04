# Startle, fNIRS and thermal imaging (Scientific Reports, 2025)

**Paper:** "Effects of startle on cognitive performance and physiological activity revealed by fNIRS and thermal imaging", *Scientific Reports* 15 (2025), doi [10.1038/s41598-025-90540-z](https://doi.org/10.1038/s41598-025-90540-z).
**Data:** the authors' OSF project `kav3p` (view-only link in the paper's data availability statement): four summary CSV files, no analysis code.
**Checked:** 2026-12-03, by Jonny Nadeau with Claude. Flagged by the round-1 screen in this repo.

## Summary

- **The main behavioural results reproduce exactly** from the posted data (table 1).
- **The exploratory trait-anxiety results cannot be reconciled with themselves.** Three effects are reported as significant, but their F-values recompute to p = .135, .123 and .063. The paper's own observed-power figures agree with the F-values, not with the printed p-values. A correlation reported as r = −.24, p = .021 would give p = .17 with the paper's 34 participants.
- **By the paper's own threshold** (α = .007 for these exploratory tests, stated in the Methods), the main effect and the two-way interaction would not be significant even at the printed p-values (.048, .037).
- The abstract's statement that "higher trait-anxiety was associated with lower task performance" rests on these results.
- The posted data has no anxiety scores, so these tests cannot be re-run. Which printed number is wrong cannot be settled from outside; only the authors can say.

## 1. Main behavioural results (reproduced)

2 × 2 repeated-measures ANOVA on efficiency (accuracy / RT), 34 participants, startle vs control sound.

| Effect | Paper | Re-computed from posted data |
|---|---|---|
| Difficulty | F(1,33) = 123, p < .001, η² = .46 | F(1,33) = 123.02, p < .0001, η²G = .462 |
| Sound | F(1,33) = 2.14, p = .15, η² = .01 | F(1,33) = 2.14, p = .153, η²G = .010 |
| Difficulty × sound | F(1,33) = 9.8, p = .004, η² = .034 | F(1,33) = 9.77, p = .0037, η²G = .034 |
| 2-back, startle vs control | t(33) = −2.96, p = .006 | t(33) = −2.96, p = .0056 |
| 0-back, startle vs control | t(33) = 1.02, p = .32 | t(33) = 1.02, p = .315 |

Means match the paper (0-back .91, 2-back .55; startle .75, control .71). The paper's SDs are somewhat larger than the SDs of participant means (for example .22 vs .18 for 2-back), probably because they were computed over a different unit. This does not affect any test.

## 2. Trait-anxiety results (internally inconsistent)

From the section "Effect of trait-anxiety" (exploratory ANCOVA with trait-anxiety as covariate):

| Effect | Printed | p from printed F(1,16) | Observed power from F (printed) | F implied by printed η² |
|---|---|---|---|---|
| Trait-anxiety | F = 2.48, p = .048, η² = .503 | .135 | .32 (.22) | 16.2 |
| × difficulty | F = 2.65, p = .037, η² = .35 | .123 | .33 (.25) | 8.6 |
| × difficulty × sound | F = 4, p = .006, η² = .21 | .063 | .47 (.48) | 4.3 |

- Rows 1 and 2: the F-values and printed power agree (non-significant). The printed p and η² do not.
- Row 3: the F-value, printed power and η² all agree with each other (p ≈ .06). Only the printed p = .006 does not.
- Correlation "r = −.24, p = .021": p would be .17 with n = 34, or .34 with n = 18 (the error df suggest 18 participants had anxiety scores).
- The degrees of freedom (1,16) are themselves unexplained in the text; the Methods say only that n "was adjusted based on data availability".

Possible innocent explanations: values copied from a different model (for example a different covariate or subsample), or a one-tailed or uncorrected test mislabelled. None of them reconciles all the printed numbers at once.

## Reproduce

```
python reproduce.py path/to/behavioral_data_summary.csv   # data from osf.io/kav3p (view-only link in the paper)
```
Output of the run used for this note: [`output.txt`](output.txt).

## Status

- Authors not yet contacted (2026-12-03). An email asking for clarification is the next step; this note will be updated with any reply.

"""Reproduce the behavioural results of:
  "Effects of startle on cognitive performance and physiological activity revealed by fNIRS and thermal imaging",
  Scientific Reports (2025), doi 10.1038/s41598-025-90540-z

Input: the authors' posted file behavioral_data_summary.csv (OSF project kav3p, view-only link given in the
paper's data availability statement). It holds one efficiency score (accuracy / RT) per participant and
condition for 34 participants. It is not redistributed here; download it from OSF and pass its path.

Usage: python reproduce.py path/to/behavioral_data_summary.csv
"""
import io
import sys

import numpy as np
import pandas as pd
from scipy import stats


def load(path):
    lines = open(path).read().strip().splitlines()
    header = [h.strip('"') for h in lines[0].strip('"').replace('""', '"').split('","')]
    return pd.read_csv(io.StringIO("\n".join(lines[1:])), header=None, names=header)


def one_df_effect(x):
    """A 1-df within-subject effect in a 2x2 repeated-measures ANOVA: F = t^2 of the per-subject contrast."""
    t = x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
    return t * t, 2 * stats.t.sf(abs(t), len(x) - 1), t


def main(path):
    D = load(path)
    n = len(D)
    zc, zs = D["zeroback_Control sound"], D["zeroback_Startle sound"]
    tc, ts = D["twoback_Control sound"], D["twoback_Startle sound"]
    print(f"participants: {n}")
    for name, x in [("difficulty", (zc + zs) / 2 - (tc + ts) / 2),
                    ("sound (startle vs control)", (zs + ts) / 2 - (zc + tc) / 2),
                    ("difficulty x sound", (ts - tc) - (zs - zc))]:
        F, p, _ = one_df_effect(x)
        print(f"{name:28s} F(1,{n - 1}) = {F:.2f}, p = {p:.4f}")
    for name, (a, b) in [("2-back: control vs startle", (tc, ts)), ("0-back: control vs startle", (zc, zs))]:
        _, p, t = one_df_effect(a - b)
        print(f"{name:28s} t({n - 1}) = {t:.2f}, p = {p:.4f}")

    # Generalized eta squared for the 2x2 within-subject design
    long = D.melt(id_vars=["PID"], value_vars=[c.name for c in (zc, zs, tc, ts)], var_name="cond", value_name="eff")
    long["diff"] = long.cond.str.startswith("two")
    long["snd"] = long.cond.str.contains("Startle")
    gm = long.eff.mean()
    ss_tot = ((long.eff - gm) ** 2).sum()
    ss_subj = 4 * ((long.groupby("PID").eff.mean() - gm) ** 2).sum()

    def ss_effect(f):
        m = long.groupby(f).eff.mean()
        return (long.groupby(f).size() * (m - gm) ** 2).sum()

    def ss_error(f):
        m = long.groupby(["PID", f]).eff.mean()
        s = long.groupby("PID").eff.mean()
        g = long.groupby(f).eff.mean()
        return 2 * sum((m[(p, l)] - s[p] - g[l] + gm) ** 2 for p in s.index for l in g.index)

    ss_d, ss_s = ss_effect("diff"), ss_effect("snd")
    ss_ds = (n * (long.groupby(["diff", "snd"]).eff.mean() - gm) ** 2).sum() - ss_d - ss_s
    e_d, e_s = ss_error("diff"), ss_error("snd")
    e_ds = ss_tot - ss_subj - ss_d - ss_s - ss_ds - e_d - e_s
    denom = ss_subj + e_d + e_s + e_ds
    for name, ss in [("difficulty", ss_d), ("sound", ss_s), ("difficulty x sound", ss_ds)]:
        print(f"generalized eta^2 {name}: {ss / (ss + denom):.3f}")


def trait_anxiety_consistency():
    """The trait-anxiety statistics as printed in the paper, recomputed. No raw data needed."""
    def observed_power(F, d1, d2, alpha=.05):
        return stats.ncf.sf(stats.f.ppf(1 - alpha, d1, d2), d1, d2, F * d1)

    print("\nTrait-anxiety results as printed (exploratory; paper's stated alpha = .007):")
    for label, F, p_rep, eta, power_rep in [("main effect", 2.48, .048, .503, .22),
                                            ("x difficulty", 2.65, .037, .35, .25),
                                            ("x difficulty x sound", 4.0, .006, .21, .48)]:
        print(f"  {label:22s} F(1,16) = {F}: recomputed p = {stats.f.sf(F, 1, 16):.3f} (printed {p_rep}); "
              f"observed power {observed_power(F, 1, 16):.2f} (printed {power_rep}); "
              f"F implied by printed eta^2 {eta}: {eta / (1 - eta) * 16:.1f}")
    r = -.24
    for n in (18, 34):
        t = abs(r) * np.sqrt((n - 2) / (1 - r * r))
        print(f"  r = -.24 with n = {n}: p = {2 * stats.t.sf(t, n - 2):.3f} (printed .021)")


if __name__ == "__main__":
    main(sys.argv[1])
    trait_anxiety_consistency()

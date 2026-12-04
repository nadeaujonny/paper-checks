"""Recompute reported p-values from APA-style test statistics and flag inconsistencies.

Extracts t, F, r, chi2 and z results written as e.g. "t(28) = 2.20, p = .036" from plain text,
recomputes the p-value (two-tailed for t, r, z), and checks it against the reported p while
allowing for rounding of both the statistic and the p-value.

A result is a *decision error* when it is inconsistent AND the reported and recomputed p fall on
different sides of .05. `onetail_explains` marks t/r/z results that become consistent when the
recomputed p is halved (a one-tailed test).
"""
import math
import re

import numpy as np
from scipy import stats

NUM = r'[-−–]?\s*\d*\.?\d+'
# p-value: digits not followed by scientific notation (1.2 × 10−6, 1e-6) or a comma decimal (0,001)
P = (r'(?P<pcmp>[=<>≤≥])\s*(?P<pval>0?\.\d+|1(?:\.0+)?|0)'
     r'(?![\d.,×xX⋅·eE\s]*(?:[×xX⋅·]\s*10|[eE][-−–+]?\d|,\d))(?![\d])')
PATTERNS = {
    't':   re.compile(r'\bt\s*\(\s*(?P<df1>\d+(?:\.\d+)?)\s*\)\s*=\s*(?P<stat>' + NUM + r')\s*[,;]\s*p\s*' + P),
    'F':   re.compile(r'\bF\s*\(\s*(?P<df1>\d+(?:\.\d+)?)\s*,\s*(?P<df2>\d+(?:\.\d+)?)\s*\)\s*=\s*(?P<stat>' + NUM + r')\s*[,;]\s*p\s*' + P),
    'r':   re.compile(r'\br\s*\(\s*(?P<df1>\d+)\s*\)\s*=\s*(?P<stat>' + NUM + r')\s*[,;]\s*p\s*' + P),
    'chi': re.compile(r'(?:χ\s*2|χ²|chi-square|χ\s*\^?2)\s*\(\s*(?P<df1>\d+)\s*(?:,\s*N\s*=\s*\d+\s*)?\)\s*=\s*(?P<stat>' + NUM + r')\s*[,;]\s*p\s*' + P),
    'z':   re.compile(r'\bz\s*=\s*(?P<stat>' + NUM + r')\s*[,;]\s*p\s*' + P),
}


def _num(s):
    return float(s.replace('−', '-').replace('–', '-').replace(' ', ''))


def _ndec(s):
    s = s.strip().replace('−', '').replace('–', '').replace('-', '')
    return len(s.split('.')[1]) if '.' in s else 0


def pvalue(kind, stat, df1, df2):
    a = abs(stat)
    if kind == 't':
        return 2 * stats.t.sf(a, df1)
    if kind == 'F':
        return stats.f.sf(stat, df1, df2) if stat >= 0 else np.nan
    if kind == 'z':
        return 2 * stats.norm.sf(a)
    if kind == 'chi':
        return stats.chi2.sf(stat, df1) if stat >= 0 else np.nan
    if kind == 'r':
        if a >= 1:
            return np.nan
        return 2 * stats.t.sf(a * math.sqrt(df1 / (1 - a * a)), df1)


def check(kind, d):
    stat = _num(d['stat'])
    k = _ndec(d['stat'])
    h = 0.5 * 10 ** (-k) if k > 0 else 0.5
    df1 = float(d['df1']) if d.get('df1') else None
    df2 = float(d['df2']) if d.get('df2') else None
    lo, hi = max(abs(stat) - h, 0), abs(stat) + h
    if kind == 'r':
        hi = min(hi, 0.9999)
    ps = [pvalue(kind, s, df1, df2) for s in (lo, hi)]
    if any(np.isnan(ps)):
        return None
    pmin, pmax = min(ps), max(ps)
    cmp = d['pcmp'].replace('≤', '<').replace('≥', '>')
    pv = float(d['pval'])
    if cmp == '=':
        kp = _ndec(d['pval'])
        hp = 0.5 * 10 ** (-kp) if kp > 0 else 0.5
        rlo, rhi = (0, 0.0005) if pv == 0 else (pv - hp, pv + hp)
    elif cmp == '<':
        rlo, rhi = 0, pv
    else:
        rlo, rhi = pv, 1
    consistent = not (pmax < rlo or pmin > rhi)
    rep_sig = rhi <= 0.05 + 1e-12 and not (cmp == '=' and pv >= 0.05)
    rep_ns = rlo >= 0.05
    decision = (not consistent) and ((rep_sig and pmin >= 0.05) or (rep_ns and pmax < 0.05))
    onetail = (not consistent) and kind in ('t', 'z', 'r') and not (pmax / 2 < rlo or pmin / 2 > rhi)
    return dict(kind=kind, stat=stat, df1=df1, df2=df2, cmp=cmp, p_rep=pv,
                p_comp=pvalue(kind, abs(stat), df1, df2),
                consistent=consistent, decision=decision, onetail_explains=onetail)


SPACED_P = re.compile(r'(\bp\s*[=<>≤≥]\s*)0\s+\.(?=\d)')


def scan(text):
    # "p = 0 .40" (a space inside the number, common in PMC full text) -> "p = 0.40"
    text = SPACED_P.sub(r'\g<1>0.', text)
    out = []
    for kind, pat in PATTERNS.items():
        for m in pat.finditer(text):
            res = check(kind, m.groupdict())
            if res:
                res['match'] = m.group(0)
                res['pos'] = m.start()
                out.append(res)
    return out

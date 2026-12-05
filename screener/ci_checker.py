"""Check reported p-values against reported 95% confidence intervals.

For an estimate reported as e.g. "OR = 1.42, 95% CI 0.91-2.10, p = .01", the interval says whether
the result can be significant at the 5% level: it is significant exactly when the interval
excludes the null value (1 for ratios, 0 for differences and regression coefficients), for the
usual Wald-type intervals. We recompute an approximate p from the interval (log scale for ratios),
allowing for rounding of every printed number, and flag clear conflicts:

  * reported p <= .05 but the interval clearly contains the null (recomputed p >= .10), or
  * reported p >= .05 but the interval clearly excludes it (recomputed p <= .01).

The 0.10 / 0.01 margins leave room for intervals from other methods (exact, profile, bootstrap),
which can disagree slightly with a Wald p-value near the boundary.
"""
import math
import re

from scipy import stats

NUM = r'[-−–]?\s?\d*\.?\d+'
RATIO = r'(?:a?ORs?|a?HRs?|a?RRs?|a?IRRs?|a?PRs?|odds ratios?|hazard ratios?|risk ratios?|rate ratios?|prevalence ratios?)'
DIFF = r'(?:β|beta|B|b|MD|SMD|mean difference)'
CI = r'95\s?%\s?(?:CI|confidence interval)\s*[:=,]?\s*'
SEP = r'\s*(?:,|;|to|–|—|\s-\s|-(?=\d))\s*'
P = r'(?P<pcmp>[=<>≤≥])\s*(?P<pval>0?\.\d+|1(?:\.0+)?)(?![\d.,×xX⋅·eE\s]*(?:[×xX⋅·]\s*10|[eE]\s*[-−–+]?\s*\d|,\d))(?!\d)'
PATTERN = re.compile(
    r'(?P<logpre>\blog[- ]?)?(?P<label>' + RATIO + '|' + DIFF + r')\s*(?:\([^()]{0,20}\)\s*)?[=:,]?\s*(?P<est>' + NUM + r')\s*[,;(\[]?\s*'
    + CI + r'[(\[]?\s*(?P<lo>' + NUM + ')' + SEP + r'(?P<hi>' + NUM + r')\s*[)\]]?'
    r'[\s,;:)\]]{0,6}\bp\s*' + P,
    re.I)
EXCLUDE_NEAR = re.compile(r'\bvs\b|versus|subgroup|non-?inferiority|equivalence|margin|over time|pleiotropy|MR-?Egger|for difference|for comparison|for trend|p[- ]trend|interaction|heterogeneity|for linearity|'
                          r'for non-?linearity|Bonferroni|FDR|adjusted p|q\s*=', re.I)


def _num(s):
    return float(s.replace('−', '-').replace('–', '-').replace(' ', ''))


def _ndec(s):
    s = s.strip().lstrip('-−–').strip()
    return len(s.split('.')[1]) if '.' in s else 0


def _p_from_ci(est, lo, hi, ratio):
    if ratio:
        if min(est, lo, hi) <= 0:
            return None
        est, lo, hi = math.log(est), math.log(lo), math.log(hi)
    se = (hi - lo) / (2 * 1.959964)
    if se <= 0:
        return None
    return 2 * stats.norm.sf(abs(est) / se)


def check(d):
    label = d['label']
    ratio = re.fullmatch(RATIO, label, re.I) is not None
    if d.get('logpre'):
        ratio = False                     # 'log OR' etc. are on the difference scale (null 0)
    est, lo, hi = _num(d['est']), _num(d['lo']), _num(d['hi'])
    if lo > hi:
        lo, hi = hi, lo
    h = {k: 0.5 * 10 ** (-_ndec(d[k])) for k in ('est', 'lo', 'hi')}
    if not (lo - h['lo'] <= est + h['est'] and est - h['est'] <= hi + h['hi']):
        return None                       # estimate outside its own interval: not this kind of report
    null = 1.0 if ratio else 0.0
    # interval clearly on one side of the null, or clearly containing it, at printed precision
    excludes = (lo - h['lo'] > null) or (hi + h['hi'] < null)
    contains = (lo + h['lo'] < null) and (hi - h['hi'] > null)
    ps = []
    for de in (-1, 0, 1):
        for dl in (-1, 0, 1):
            for dh in (-1, 0, 1):
                p = _p_from_ci(est + de * h['est'], lo + dl * h['lo'], hi + dh * h['hi'], ratio)
                if p is not None:
                    ps.append(p)
    if not ps:
        return None
    pmin, pmax = min(ps), max(ps)
    cmp = d['pcmp'].replace('≤', '<').replace('≥', '>')
    pv = float(d['pval'])
    kp = _ndec(d['pval'])
    hp = 0.5 * 10 ** (-kp) if kp else 0.5
    rep_sig = (cmp == '<' and pv <= 0.05) or (cmp == '=' and pv + hp <= 0.05)
    rep_ns = (cmp == '>' and pv >= 0.05) or (cmp == '=' and pv - hp >= 0.05)
    conflict = (rep_sig and contains and pmin >= 0.10) or (rep_ns and excludes and pmax <= 0.01)
    if conflict and not ratio and min(est, lo, hi) > 0:
        # exponentiated coefficients are often labelled beta/b; if the ratio reading removes the conflict, skip
        pr = _p_from_ci(est, lo, hi, True)
        r_excl, r_cont = (lo - h['lo'] > 1) or (hi + h['hi'] < 1), (lo + h['lo'] < 1) and (hi - h['hi'] > 1)
        if pr is not None and not ((rep_sig and r_cont and pr >= 0.10) or (rep_ns and r_excl and pr <= 0.01)):
            conflict = False
    return dict(kind='ratio' if ratio else 'difference', est=est, lo=lo, hi=hi, cmp=cmp, p_rep=pv,
                p_from_ci_min=pmin, p_from_ci_max=pmax, ci_excludes_null=excludes,
                ci_contains_null=contains, conflict=conflict)


def scan_ci(text):
    text = re.sub(r'(\bp\s*[=<>≤≥]\s*)0\s+\.(?=\d)', r'\g<1>0.', text)
    out = []
    for m in PATTERN.finditer(text):
        res = check(m.groupdict())
        if res is None:
            continue
        ctx = text[max(0, m.start() - 120): m.end() + 40]
        res['excluded_context'] = bool(EXCLUDE_NEAR.search(ctx))
        res['match'] = m.group(0)
        res['pos'] = m.start()
        out.append(res)
    return out

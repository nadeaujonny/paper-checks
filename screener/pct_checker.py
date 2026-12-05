"""Check 3: counts versus percentages.

Finds proportions printed with both the count and the denominator, such as
"34/120 (28.3%)" or "28.3% (34/120)" or "34 of 120 (28.3%)", recomputes
100 * count / denominator, and flags percentages that cannot come from the
printed count and denominator under any ordinary rounding (half-up, half-even,
or truncation) of the printed number of decimals.

Skipped: weighted, imputed or adjusted percentages (the denominator is then not
the printed one), counts larger than the denominator, denominators below 2, and
month/year dates such as 12/2020.
"""
import re

NUM = r'\d{1,3}(?:[,\u2009 ]\d{3})+(?!\d)|\d+'   # 1,234 or 1 234 or 1234
PCT = r'\d{1,3}(?:\.\d+)?'
FRAC = r'(?P<x>' + NUM + r')\s*(?:/|of|out of)\s*(?P<y>' + NUM + r')'
PAT_A = re.compile(r'(?<![\d.,/])' + FRAC + r'\s*[\(\[]\s*(?P<p>' + PCT + r')\s*%\s*[\)\],;]')
PAT_B = re.compile(r'(?<![\d.<>≤≥])(?<![<>≤≥] )(?P<p>' + PCT + r')\s*%\s*[\(\[]\s*(?:n\s*=\s*)?' + FRAC + r'\s*[\)\],;]')
EXCLUDE_NEAR = re.compile(r'weight|less than|more than|fewer than|over|under|at least|up to|change|increase|decrease|growth|imput|adjusted|standardi[sz]ed|age-?adjusted|estimated|projected', re.I)


def _int(s):
    return int(re.sub(r'[,\u2009 ]', '', s))


def check(x, y, p_str):
    """Return dict with recomputed percentage and whether the printed one fits."""
    dec = len(p_str.split('.')[1]) if '.' in p_str else 0
    p = float(p_str)
    true = 100.0 * x / y
    unit = 10 ** -dec
    # consistent if the printed value is the true value rounded or truncated to dec places
    ok = abs(true - p) <= unit / 2 + 1e-9 or (0 <= true - p < unit + 1e-9)
    return dict(x=x, y=y, p_rep=p, decimals=dec, p_true=round(true, 4),
                diff=round(p - true, 4), consistent=ok,
                big=abs(p - true) >= max(1.0, 2 * unit))


def scan_pct(text, context_chars=80):
    text = re.sub(r'(?<=\d)[·\u00b7\u2219](?=\d)', '.', text)   # Lancet-style decimal point
    out = []
    for pat in (PAT_A, PAT_B):
        for m in pat.finditer(text):
            x, y = _int(m.group('x')), _int(m.group('y'))
            if y < 2 or x > y or (1900 <= y <= 2099 and x <= 12 and ',' not in m.group('y')):
                continue   # not a proportion, or a month/year date
            if y in (1000, 10000, 100000, 1000000):
                continue   # a rate per 1,000 / 100,000, not a count
            r = check(x, y, m.group('p'))
            pre = text[max(0, m.start() - context_chars):m.end() + 20]
            r.update(match=m.group(0), pos=m.start(), excluded_context=bool(EXCLUDE_NEAR.search(pre)))
            out.append(r)
    out.sort(key=lambda r: r['pos'])
    return out

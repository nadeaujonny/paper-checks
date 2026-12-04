"""Hand-built cases with known answers. Run: python -m pytest screener/test_checker.py"""
from checker import scan

CASES = [
    # text, consistent, decision error, explained by a one-tailed test
    ("t(28) = 2.20, p = .036", True, False, False),
    ("t(28) = 2.20, p = .36", False, True, False),
    ("t(28) = 1.50, p < .05", False, True, False),
    ("F(1, 40) = 4.10, p = .050", True, False, False),   # true p = .0496 rounds to .050
    ("F(2, 100) = 3.00, p = .01", False, True, False),
    ("r(48) = .30, p = .034", True, False, False),
    ("χ2(1, N = 100) = 3.84, p = .05", True, False, False),
    ("z = 1.70, p = .045", False, True, True),           # one-tailed p = .045
    ("t(30) = −2.75, p = .010", True, False, False),
]


def test_cases():
    for text, cons, dec, one in CASES:
        r = scan(text)
        assert len(r) == 1, text
        r = r[0]
        assert (r['consistent'], r['decision'], r['onetail_explains']) == (cons, dec, one), text


def test_not_extracted():
    # scientific-notation and comma-decimal p-values are skipped rather than misread
    assert scan("t(13) = 7.87, p = 1.2 × 10−6") == []
    assert scan("t(13) = 7.87, p = 0,001") == []
    assert scan("z = 6.7, p = 1e-11") == []


def test_spaced_p():
    # PMC full text sometimes splits the number: "p = 0 .40"
    r = scan("t(19) = 0.86, p = 0 .40")
    assert len(r) == 1 and r[0]['p_rep'] == 0.40 and r[0]['consistent']

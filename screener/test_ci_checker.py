"""Hand-built cases for the CI-vs-p checker. Run: python -m pytest test_ci_checker.py"""
from ci_checker import scan_ci


def one(text):
    r = scan_ci(text)
    assert len(r) == 1, (text, r)
    return r[0]


def test_consistent_ratio():
    # OR 1.50 (1.10-2.05): log-scale z = 2.56, p = .010
    r = one("OR = 1.50, 95% CI 1.10–2.05, p = .010")
    assert r['kind'] == 'ratio' and r['ci_excludes_null'] and not r['conflict']


def test_conflict_sig_but_ci_contains_one():
    r = one("aOR = 1.20, 95% CI 0.80–1.80, p = 0.01")
    assert r['ci_contains_null'] and r['conflict']


def test_conflict_ns_but_ci_excludes_one():
    r = one("HR = 2.40 (95% CI: 1.60–3.60), p = 0.21")
    assert r['ci_excludes_null'] and r['conflict']


def test_borderline_not_flagged():
    # CI just touches 1 at printed precision and p = .04: different CI methods can do this
    r = one("RR = 1.30, 95% CI 1.00–1.69, p = 0.04")
    assert not r['conflict']


def test_difference_scale():
    r = one("β = 0.25, 95% CI [−0.15, 0.65], p < .001")
    assert r['kind'] == 'difference' and r['ci_contains_null'] and r['conflict']
    r = one("mean difference = −3.1, 95% CI −5.2 to −1.0, p = .004")
    assert r['ci_excludes_null'] and not r['conflict']


def test_estimate_outside_interval_skipped():
    assert scan_ci("OR = 3.50, 95% CI 1.10–2.05, p = .010") == []


def test_sci_notation_and_pairing():
    assert scan_ci("β = −0.143, 95%CI = −0.175 to −0.111, p = 1.2 × 10 −18") == []
    # p after the interval belongs to the next estimate here, so nothing is paired
    assert scan_ci("( p = 0.01, b = 0.88, 95% CI [0.23, 1.54]), but not HEP ( p = 0.20, b = 0.48") == []


def test_jama_style_and_exponentiated_beta():
    r = one("(OR, 1.20; 95% CI, 0.80-1.80; P = .01)")
    assert r['kind'] == 'ratio' and r['conflict']
    # an exponentiated coefficient labelled beta: ratio reading is consistent with p = .06
    assert not one("(β = 0.863; 95% CI, 0.738 to 1.008; P = .06)")['conflict']
    assert one("Historic redlining (β = 0.02; 95% CI, −0.05 to 0.08; P = .001)")['conflict']


def test_round5_false_alarms():
    assert scan_ci("HR = 0.24, 95% CI = 0.12–0.48, P = 1.6E − 05") == []
    assert not one("(log OR, 1.65 [95% CI, 0.74-2.56]; P < .001)")['conflict']
    r = one("the upper boundary was below the predefined margin (HR, 0.88; 95% CI, 0.70-1.09; P = .001)")
    assert r['excluded_context']

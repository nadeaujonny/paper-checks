from pct_checker import scan_pct, check


def one(t):
    r = scan_pct(t)
    assert len(r) == 1, r
    return r[0]


def test_consistent_forms():
    assert one("events occurred in 34/120 (28.3%) patients")['consistent']
    assert one("mortality was 28.3% (34/120) in the control arm")['consistent']
    assert one("34 of 120 (28%) had the outcome")['consistent']
    assert one("1,234/5,678 (21.7%) were women")['consistent']


def test_rounding_and_truncation():
    assert check(1, 3, "33.3")['consistent']        # 33.333
    assert check(2, 3, "66.7")['consistent']        # 66.667 half-up
    assert check(2, 3, "66.6")['consistent']        # truncated
    assert check(1, 8, "12.5")['consistent']
    assert check(1, 8, "13")['consistent']          # 12.5 half-up
    assert check(1, 8, "12")['consistent']          # half-even / truncation


def test_inconsistent():
    r = one("responders: 34/120 (32.3%)")
    assert not r['consistent'] and r['big']
    r = one("responders: 34/120 (28.5%)")
    assert not r['consistent'] and not r['big']


def test_skips():
    assert scan_pct("on 12/2020 (5%)") == []        # a date
    assert scan_pct("150/120 (125%)") == []         # count > denominator
    assert one("weighted prevalence 34/120 (40.1%)")['excluded_context']
    assert scan_pct("p = 0.03/0.05 (10%)") == []    # decimals are not counts


def test_round1_false_alarms():
    assert one("colonised in 21·1% (413/1955) of cases")['consistent']          # Lancet decimal point
    assert one("33% (495/1 496) of neonatal deaths")['consistent']             # space thousands
    assert scan_pct("PDQ-39 mobility scores < 50% (8/10)") == []               # threshold, not proportion
    assert scan_pct("anticipated 68.4% (300/100,000) of outbreaks") == []      # a rate

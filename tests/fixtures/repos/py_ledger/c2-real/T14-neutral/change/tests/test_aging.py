from ledger.aging import aging_bucket


def test_aging_bucket_not_overdue_is_current():
    assert aging_bucket(0) == "current"
    assert aging_bucket(-3) == "current"


def test_aging_bucket_inside_each_bucket():
    assert aging_bucket(15) == "1-30"
    assert aging_bucket(45) == "31-60"
    assert aging_bucket(75) == "61-90"


def test_aging_bucket_long_overdue():
    assert aging_bucket(120) == "90+"


def test_aging_bucket_boundaries_fall_in_lower_bucket():
    assert aging_bucket(30) == "1-30"
    assert aging_bucket(60) == "31-60"
    assert aging_bucket(90) == "61-90"
    assert aging_bucket(91) == "90+"

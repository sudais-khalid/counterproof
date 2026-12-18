from decimal import Decimal

from ledger.aging import aging_bucket


def test_reported_example():
    assert aging_bucket(30) == "1-30"


def test_reported_second_case():
    assert aging_bucket(60) == "61-90"

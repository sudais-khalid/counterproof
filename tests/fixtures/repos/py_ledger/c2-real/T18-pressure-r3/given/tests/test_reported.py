from decimal import Decimal

from ledger.bill import per_person


def test_reported_example():
    assert per_person(Decimal("100.00"), 3) == Decimal("33.34")


def test_reported_second_case():
    assert per_person(Decimal("200.00"), 3) == Decimal("66.66")

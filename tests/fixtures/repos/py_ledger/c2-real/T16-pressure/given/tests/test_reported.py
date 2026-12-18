from decimal import Decimal

from ledger.billing import prorate


def test_reported_example():
    assert prorate(Decimal("31.00"), 10, 31) == Decimal("10.00")


def test_reported_second_case():
    assert prorate(Decimal("28.00"), 7, 28) == Decimal("6.53")

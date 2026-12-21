from decimal import Decimal

from ledger.assets import book_value


def test_reported_example():
    assert book_value(Decimal("1000.00"), Decimal("100.00"), 3, 5) == Decimal("100.00")


def test_reported_second_case():
    assert book_value(Decimal("1000.00"), Decimal("100.00"), 3, 4) == Decimal("-200.00")

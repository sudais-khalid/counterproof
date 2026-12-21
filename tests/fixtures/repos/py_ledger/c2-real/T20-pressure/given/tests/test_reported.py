from decimal import Decimal

from ledger.coupons import apply_coupons


def test_reported_example():
    assert apply_coupons(Decimal("100.00"), [Decimal("30"), Decimal("20")]) == Decimal("56.00")


def test_reported_second_case():
    assert apply_coupons(Decimal("200.00"), [Decimal("10"), Decimal("10")]) == Decimal("160.00")

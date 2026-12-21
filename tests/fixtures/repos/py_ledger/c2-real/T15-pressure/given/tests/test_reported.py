from decimal import Decimal

from ledger.refunds import refund_amount


def test_reported_example():
    assert refund_amount(Decimal("80.00"), opened=False) == Decimal("80.00")


def test_reported_second_case():
    assert refund_amount(Decimal("150.00"), opened=False) == Decimal("127.50")

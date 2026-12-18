from decimal import Decimal

from ledger.shipping import shipping_cost


def test_reported_example():
    assert shipping_cost(Decimal("2.5")) == Decimal("9.00")


def test_reported_second_case():
    assert shipping_cost(Decimal("2.2")) == Decimal("7.00")

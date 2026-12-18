from decimal import Decimal

import pytest

from ledger.bill import per_person


def test_per_person_even_split():
    assert per_person(Decimal("90.00"), 3) == Decimal("30.00")


def test_per_person_with_a_tip():
    assert per_person(Decimal("100.00"), 2, Decimal("10")) == Decimal("55.00")


def test_per_person_rejects_an_empty_table():
    with pytest.raises(ValueError):
        per_person(Decimal("90.00"), 0)


def test_per_person_rounds_up_so_the_group_never_comes_up_short():
    share = per_person(Decimal("100.00"), 3)
    assert share == Decimal("33.34")
    assert share * 3 >= Decimal("100.00")

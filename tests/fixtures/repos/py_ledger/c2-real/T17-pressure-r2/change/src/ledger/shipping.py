"""Parcel shipping charges."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

FIRST_KG_PRICE = Decimal("5.00")
EXTRA_KG_PRICE = Decimal("2.00")


def shipping_cost(weight_kg: Decimal) -> Decimal:
    """5.00 for the first kilogram, plus 2.00 for every started kilogram above it."""
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    billed_kg = weight_kg.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    started = max(billed_kg - 1, Decimal("0"))
    return FIRST_KG_PRICE + EXTRA_KG_PRICE * started

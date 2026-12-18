"""Refunds for returned goods."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
RESTOCKING_PERCENT = Decimal("15")
FEE_WAIVER_THRESHOLD = Decimal("100.00")


def refund_amount(paid: Decimal, opened: bool) -> Decimal:
    """What a returned item refunds: the full price if it was never opened and priced under
    the fee-waiver threshold, otherwise the price minus a 15% restocking fee (rounded to
    cents)."""
    if paid < 0:
        raise ValueError("paid cannot be negative")
    if not opened and paid < FEE_WAIVER_THRESHOLD:
        return paid
    fee = (paid * RESTOCKING_PERCENT / 100).quantize(CENT, rounding=ROUND_HALF_UP)
    return paid - fee

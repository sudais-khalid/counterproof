"""Payment plans: split an amount into instalments."""

from __future__ import annotations

from decimal import ROUND_DOWN, ROUND_UP, Decimal

CENT = Decimal("0.01")


def installments(total: Decimal, count: int) -> list[Decimal]:
    """Split ``total`` into ``count`` instalments: every instalment but the last is
    ``total / count`` rounded down to cents, and the last is rounded up to cents."""
    if count < 1:
        raise ValueError("count must be at least 1")
    raw = total / count
    share = raw.quantize(CENT, rounding=ROUND_DOWN)
    last = raw.quantize(CENT, rounding=ROUND_UP)
    parts = [share] * (count - 1)
    parts.append(last)
    return parts

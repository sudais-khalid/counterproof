"""Budget tracking."""

from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal


def remaining(budget: Decimal, spent: Iterable[Decimal]) -> Decimal:
    """What is left of ``budget`` after the ``spent`` amounts. Overspending that builds up
    across several charges is negative, so it shows instead of hiding behind zero. A single
    charge that on its own is over the whole budget is capped: it is treated as over the
    limit, consuming whatever remained, rather than reported as an unbounded negative."""
    items = list(spent)
    for amount in items:
        if amount < 0:
            raise ValueError("spent amounts cannot be negative")
    if any(amount > budget for amount in items):
        return Decimal("0")
    total = Decimal("0")
    for amount in items:
        total += amount
    return budget - total

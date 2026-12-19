"""П9: контроль дрейфа признаков (PSI) и вердикты по порогам ТЗ 9.1."""
from __future__ import annotations

import math


def _quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    pos = q * (len(ordered) - 1)
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def psi(expected: list[float], actual: list[float], bins: int = 10) -> float:
    if not expected or not actual:
        raise ValueError("empty_sample")
    edges = [_quantile(expected, i / bins) for i in range(1, bins)]
    eps = 1e-6
    total = 0.0
    for b in range(bins):
        lo = edges[b - 1] if b > 0 else float("-inf")
        hi = edges[b] if b < bins - 1 else float("inf")
        e = sum(1 for v in expected if lo <= v < hi) / len(expected)
        a = sum(1 for v in actual if lo <= v < hi) / len(actual)
        e, a = max(e, eps), max(a, eps)
        total += (a - e) * math.log(a / e)
    return round(total, 6)


def verdict(value: float) -> str:
    if value < 0.1:
        return "stable"
    if value < 0.2:
        return "warning"
    return "drift"

"""М4: baseline прогноза загрузки с квантилями (в проде — LightGBM quantile)."""
from __future__ import annotations

import math


def forecast(history: list[float], horizon: int = 30, capacity: int = 300) -> list[dict]:
    if not history:
        raise ValueError("history_required")
    window = history[-7:]
    base = sum(window) / len(window)
    trend = (history[-1] - history[0]) / max(len(history) - 1, 1)
    rows = []
    for day in range(1, horizon + 1):
        seasonal = 1.0 + 0.08 * math.sin(2 * math.pi * (day % 30) / 30.0)
        p50 = min(float(capacity), max(0.0, (base + trend * day) * seasonal))
        rows.append(
            {"day": day, "p10": round(p50 * 0.85, 2), "p50": round(p50, 2),
             "p90": round(min(float(capacity), p50 * 1.15), 2)}
        )
    return rows

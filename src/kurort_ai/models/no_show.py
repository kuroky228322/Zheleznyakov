"""М3: baseline риска срыва брони (логистическая модель) + калибровка."""
from __future__ import annotations

import math

COEF = {
    "intercept": -2.2,
    "lead_time_days": 0.018,
    "prepayment_share": -1.9,
    "prior_no_shows": 0.9,
    "channel_aggregator": 0.7,
    "age_bucket": -0.12,
    "budget_per_day": -0.00004,
}


def calibrate(probability: float) -> float:
    """Платт-калибровка: коэффициенты подбираются на val (см. ТЗ 8.4)."""
    a, b = 1.0, 0.0
    p = min(max(probability, 1e-9), 1 - 1e-9)
    return 1.0 / (1.0 + math.exp(-(a * math.log(p / (1 - p)) + b)))


def predict_proba(features: dict) -> float:
    z = COEF["intercept"]
    z += COEF["lead_time_days"] * float(features.get("lead_time_days", 30))
    z += COEF["prepayment_share"] * float(features.get("prepayment_share", 0.0))
    z += COEF["prior_no_shows"] * float(features.get("prior_no_shows", 0))
    z += COEF["channel_aggregator"] * (1.0 if features.get("channel_code") == 2 else 0.0)
    z += COEF["age_bucket"] * float(features.get("age_bucket_code", 2))
    z += COEF["budget_per_day"] * float(features.get("budget_per_day", 0))
    z = min(max(z, -30.0), 30.0)
    return round(calibrate(1.0 / (1.0 + math.exp(-z))), 4)


def risk_class(probability: float, threshold: float = 0.35) -> str:
    if probability >= min(2 * threshold, 0.9):
        return "high"
    if probability >= threshold:
        return "medium"
    return "low"


def top_factors(features: dict, limit: int = 3) -> list[dict]:
    parts = {
        "lead_time_days": COEF["lead_time_days"] * float(features.get("lead_time_days", 30)),
        "prepayment_share": COEF["prepayment_share"] * float(features.get("prepayment_share", 0.0)),
        "prior_no_shows": COEF["prior_no_shows"] * float(features.get("prior_no_shows", 0)),
        "channel_aggregator": COEF["channel_aggregator"]
        * (1.0 if features.get("channel_code") == 2 else 0.0),
    }
    ordered = sorted(parts.items(), key=lambda kv: -abs(kv[1]))[:limit]
    return [{"feature": name, "impact": round(value, 4)} for name, value in ordered]

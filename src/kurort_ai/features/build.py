"""П2: детерминированный генератор признаков (online/offline parity)."""
from __future__ import annotations

from datetime import date

from kurort_ai.ingest.validate import assert_no_leakage

GOALS = ("rehabilitation", "stress", "detox", "cardio", "weight")
SEASONS = ("winter", "spring", "summer", "autumn")
AGE_BUCKETS = ("child", "18-35", "36-55", "56+")
CHANNELS = {"web": 0, "phone": 1, "aggregator": 2, "bot": 3}
FEATURE_NAMES = (
    "age",
    "age_bucket_code",
    "sex_male",
    "bmi",
    "bmi_missing",
    "icd10_count",
    "pregnant",
    "budget_per_day",
    "duration_days",
    "lead_time_days",
    "prepayment_share",
    "prior_no_shows",
    "season_code",
    "channel_code",
) + tuple("goal_" + g for g in GOALS)


def bmi(weight_kg: float, height_cm: float) -> float:
    if height_cm <= 0:
        return 0.0
    return round(weight_kg / ((height_cm / 100.0) ** 2), 2)


def age_bucket(age: int) -> str:
    if age < 18:
        return "child"
    if age <= 35:
        return "18-35"
    if age <= 55:
        return "36-55"
    return "56+"


def season(month: int) -> str:
    return SEASONS[(month % 12) // 3]


def build_features(profile: dict, context: dict | None = None) -> dict[str, float]:
    context = context or {}
    assert_no_leakage(set(profile) | set(context))
    weight, height = profile.get("weight_kg"), profile.get("height_cm")
    measured = bmi(float(weight), float(height)) if weight and height else 0.0
    bmi_value = float(profile.get("bmi") or measured)
    age = int(profile.get("age") or 0)
    duration = float(profile.get("duration_days") or 14)
    budget = float(profile.get("budget_rub") or 0)
    month = int(context.get("arrival_month") or date.today().month)
    goals = set(profile.get("goals") or [])
    feats: dict[str, float] = {
        "age": float(age),
        "age_bucket_code": float(AGE_BUCKETS.index(age_bucket(age))),
        "sex_male": 1.0 if profile.get("sex") == "M" else 0.0,
        "bmi": bmi_value,
        "bmi_missing": 0.0 if bmi_value else 1.0,
        "icd10_count": float(len(profile.get("icd10") or [])),
        "pregnant": 1.0 if profile.get("pregnant") else 0.0,
        "budget_per_day": round(budget / duration, 2) if duration else 0.0,
        "duration_days": duration,
        "lead_time_days": float(context.get("lead_time_days", 30)),
        "prepayment_share": float(context.get("prepayment_share", 0.0)),
        "prior_no_shows": float(context.get("prior_no_shows", 0)),
        "season_code": float(SEASONS.index(season(month))),
        "channel_code": float(CHANNELS.get(str(context.get("channel", "web")), 0)),
    }
    for goal in GOALS:
        feats["goal_" + goal] = 1.0 if goal in goals else 0.0
    return feats

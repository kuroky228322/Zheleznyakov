from kurort_ai.features.build import (
    FEATURE_NAMES, age_bucket, bmi, build_features, season,
)


def test_bmi_and_buckets():
    assert bmi(90, 180) == 27.78
    assert bmi(90, 0) == 0.0
    assert age_bucket(10) == "child" and age_bucket(30) == "18-35"
    assert age_bucket(50) == "36-55" and age_bucket(70) == "56+"
    assert season(1) == "winter" and season(7) == "summer"


def test_feature_vector_contract():
    profile = {"age": 54, "sex": "M", "weight_kg": 100, "height_cm": 180,
               "goals": ["rehabilitation"], "budget_rub": 90000, "duration_days": 14,
               "icd10": ["I10", "M42"]}
    feats = build_features(profile, {"arrival_month": 2, "channel": "aggregator"})
    assert set(feats) == set(FEATURE_NAMES)
    assert feats["bmi"] == 30.86 and feats["bmi_missing"] == 0.0
    assert feats["goal_rehabilitation"] == 1.0 and feats["goal_weight"] == 0.0
    assert feats["season_code"] == 0.0 and feats["channel_code"] == 2.0
    assert feats["budget_per_day"] == 6428.57


def test_missing_bmi_flag():
    feats = build_features({"age": 40, "sex": "F"})
    assert feats["bmi_missing"] == 1.0

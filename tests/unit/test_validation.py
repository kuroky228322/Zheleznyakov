import pytest

from kurort_ai.ingest.validate import assert_no_leakage, validate_profile


def test_profile_validation():
    assert validate_profile({"age": 40, "sex": "M", "icd10": ["I10"]}) == []
    errors = validate_profile({"age": 200, "sex": "X", "icd10": ["qq"], "budget_rub": -1})
    assert {"invalid_age", "invalid_sex", "invalid_icd10:qq", "invalid_budget"} <= set(errors)
    assert "missing_required:age" in validate_profile({"sex": "F"})
    assert "inconsistent_pregnancy" in validate_profile({"age": 30, "sex": "M", "pregnant": True})


def test_leakage_guard():
    assert_no_leakage(["age", "bmi"])
    with pytest.raises(ValueError, match="leakage_detected"):
        assert_no_leakage(["age", "payment_status"])

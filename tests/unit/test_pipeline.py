from kurort_ai.config import Settings
from kurort_ai.serving.orchestrator import recommend

PAYLOAD = {
    "request_id": "test-1",
    "profile": {"age": 54, "sex": "M", "icd10": ["I10", "M42"], "goals": ["rehabilitation"],
                "budget_rub": 90000, "duration_days": 14, "bmi": 31.2},
    "context": {"channel": "web", "booking": True, "lead_time_days": 60, "prepayment_share": 0.2},
    "options": {"top_n": 5},
}


def test_pipeline_happy_path():
    out = recommend(PAYLOAD, Settings())
    assert out["model_version"] and out["featureset_version"]
    assert 0 < len(out["items"]) <= 5
    assert "PRG-018" in out["excluded_by_rules"]
    assert all(i["program_id"] != "PRG-018" for i in out["items"])
    assert out["no_show"]["probability"] > 0 and out["latency_ms"] < 300
    assert out["fallback_used"] is False


def test_pipeline_fallback_and_validation():
    cold = dict(PAYLOAD, profile={"age": 40, "sex": "F", "goals": ["unknown"]})
    assert recommend(cold, Settings())["fallback_used"] is True
    bad = dict(PAYLOAD, profile={"age": -5, "sex": "M"})
    assert recommend(bad, Settings())["error"] == "validation_failed"


def test_pipeline_no_show_absent_without_booking():
    payload = dict(PAYLOAD, context={"channel": "web"})
    assert recommend(payload, Settings())["no_show"] is None

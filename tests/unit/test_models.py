import pytest

from kurort_ai.catalog import load_catalog
from kurort_ai.models.no_show import predict_proba, risk_class, top_factors
from kurort_ai.models.occupancy import forecast
from kurort_ai.models.ranker import rank
from kurort_ai.models.retriever import retrieve

PROFILE = {"age": 54, "sex": "M", "icd10": ["M42"], "goals": ["rehabilitation"],
           "budget_rub": 90000, "duration_days": 14}


def test_retriever_and_ranker():
    catalog = load_catalog()
    candidates = retrieve(PROFILE, catalog, limit=3)
    assert 0 < len(candidates) <= 3
    assert retrieve({"age": 40, "sex": "F", "goals": ["unknown"]}, catalog) == []
    items = rank(PROFILE, catalog, top_n=5)
    assert len(items) == 5
    assert items[0]["program_id"] == "PRG-018"
    assert all(0.0 <= i["score"] <= 1.0 for i in items)
    assert items == rank(PROFILE, catalog, top_n=5)
    assert len(items[0]["reasons"]) == 3


def test_no_show_monotonic_and_bounded():
    early = predict_proba({"lead_time_days": 5, "prepayment_share": 1.0})
    late = predict_proba({"lead_time_days": 120, "prepayment_share": 0.0, "channel_code": 2})
    assert 0.0 <= early < late <= 1.0
    assert risk_class(0.05) == "low" and risk_class(0.4) == "medium" and risk_class(0.95) == "high"
    assert len(top_factors({"lead_time_days": 90})) == 3


def test_occupancy_quantiles_ordered():
    rows = forecast([200, 210, 205, 220, 230, 225, 240], horizon=45, capacity=300)
    assert len(rows) == 45
    assert all(r["p10"] <= r["p50"] <= r["p90"] <= 300 for r in rows)
    with pytest.raises(ValueError):
        forecast([])

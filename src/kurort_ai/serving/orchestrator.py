"""П7: онлайн-пайплайн recommendation (ТЗ 6). Бюджет p95 <= 300 мс без LLM."""
from __future__ import annotations

import time

from kurort_ai import FEATURESET_VERSION, MODEL_VERSIONS
from kurort_ai.catalog import load_catalog
from kurort_ai.config import Settings
from kurort_ai.features.build import build_features
from kurort_ai.ingest.validate import validate_profile
from kurort_ai.llm.explain import template_explanation
from kurort_ai.models.no_show import predict_proba, risk_class, top_factors
from kurort_ai.models.ranker import rank
from kurort_ai.models.retriever import retrieve
from kurort_ai.rules.engine import screen


def recommend(payload: dict, settings: Settings | None = None) -> dict:
    settings = settings or Settings.from_env()
    started = time.perf_counter()
    profile = payload.get("profile") or {}
    context = payload.get("context") or {}
    options = payload.get("options") or {}
    errors = validate_profile(profile)
    if errors:
        return {"error": "validation_failed", "details": errors,
                "request_id": payload.get("request_id")}
    catalog = load_catalog()
    screening = screen(profile, catalog)
    features = build_features(profile, context)
    candidates = retrieve(profile, screening["allowed"], limit=50)
    fallback = not candidates
    if fallback:
        candidates = sorted(screening["allowed"], key=lambda p: -p.rating)[:10]
    items = rank(profile, candidates, top_n=int(options.get("top_n", settings.top_n)))
    for item in items:
        check = screening["checks"][item["program_id"]]
        item["medical_status"] = "needs_physician_review" if check["requires_physician"] else "allowed"
        item["medical_findings"] = check["findings"]
        sources = ["passport:" + item["program_id"], check["ontology_version"]]
        item["explanation"] = template_explanation(item["title"], item["reasons"], sources)
    no_show = None
    if context.get("booking"):
        probability = predict_proba(features)
        no_show = {
            "probability": probability,
            "risk_class": risk_class(probability, settings.no_show_threshold),
            "factors": top_factors(features),
            "model_version": MODEL_VERSIONS["no_show"],
        }
    return {
        "request_id": payload.get("request_id"),
        "model_version": MODEL_VERSIONS["ranker"],
        "featureset_version": FEATURESET_VERSION,
        "items": items,
        "excluded_by_rules": screening["excluded"],
        "no_show": no_show,
        "fallback_used": fallback,
        "escalate_to_physician": not screening["allowed"],
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
    }

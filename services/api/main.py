"""REST API v1 (ТЗ 4.2). Запуск: uvicorn services.api.main:app --port 8080."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException

from kurort_ai import __version__
from kurort_ai.config import Settings
from kurort_ai.models.occupancy import forecast
from kurort_ai.serving.orchestrator import recommend

app = FastAPI(title="KURORT.AI API", version=__version__)
SETTINGS = Settings.from_env()


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok", "version": __version__, "env": SETTINGS.env}


@app.get("/readyz")
def readyz() -> dict:
    return {"status": "ready", "llm_enabled": SETTINGS.llm_enabled}


@app.post("/v1/recommendations")
def recommendations(payload: dict) -> dict:
    result = recommend(payload, SETTINGS)
    if result.get("error"):
        raise HTTPException(status_code=422, detail=result)
    return result


@app.post("/v1/risk/no-show")
def no_show(payload: dict) -> dict:
    context = dict(payload.get("context") or {}, booking=True)
    result = recommend(dict(payload, context=context), SETTINGS)
    if result.get("error"):
        raise HTTPException(status_code=422, detail=result)
    return result["no_show"] or {}


@app.post("/v1/forecast/occupancy")
def occupancy(payload: dict) -> dict:
    history = payload.get("history") or []
    if not history:
        raise HTTPException(status_code=422, detail="history_required")
    horizon = int(payload.get("horizon", 30))
    series = forecast(history, horizon)
    return {"horizon": len(series), "series": series}

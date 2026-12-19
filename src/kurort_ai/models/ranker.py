"""М2: baseline ранжирование (в проде — CatBoost LambdaMART, интерфейс сохранён)."""
from __future__ import annotations

from kurort_ai.catalog import Program

WEIGHTS = {
    "indication_match": 1.8,
    "goal_match": 1.4,
    "budget_fit": 1.1,
    "duration_fit": 0.6,
    "price_efficiency": 0.5,
    "intensity_fit": 0.4,
}


def _components(profile: dict, program: Program) -> dict[str, float]:
    codes = {str(c).upper() for c in profile.get("icd10") or []}
    goals = set(profile.get("goals") or [])
    budget = float(profile.get("budget_rub") or 0)
    want_days = float(profile.get("duration_days") or program.duration_days)
    if not budget:
        budget_fit = 0.6
    else:
        budget_fit = 1.0 if program.price_rub <= budget else 0.4
    return {
        "indication_match": 1.0 if codes & set(program.icd10_indications) else 0.0,
        "goal_match": len(goals & set(program.goals)) / max(len(goals), 1),
        "budget_fit": budget_fit,
        "duration_fit": max(0.0, 1.0 - abs(program.duration_days - want_days) / 14.0),
        "price_efficiency": min(1.0, 60000.0 / max(program.price_rub, 1)),
        "intensity_fit": {"low": 1.0, "medium": 0.7, "high": 0.4}[program.intensity],
    }


def score(profile: dict, program: Program) -> tuple[float, list[dict]]:
    comps = _components(profile, program)
    total = sum(WEIGHTS.values())
    contributions = {name: WEIGHTS[name] * value / total for name, value in comps.items()}
    reasons = [
        {"feature": name, "contribution": round(value, 4)}
        for name, value in sorted(contributions.items(), key=lambda kv: -kv[1])[:3]
    ]
    return round(sum(contributions.values()), 6), reasons


def rank(profile: dict, candidates: list[Program], top_n: int = 5) -> list[dict]:
    items = []
    for program in candidates:
        value, reasons = score(profile, program)
        items.append(
            {"program_id": program.program_id, "title": program.title, "score": value,
             "price_rub": program.price_rub, "reasons": reasons}
        )
    items.sort(key=lambda item: (-item["score"], item["program_id"]))
    return items[:top_n]

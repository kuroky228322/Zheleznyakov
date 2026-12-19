"""М1: контентный отбор кандидатов (baseline двухбашенной модели + ANN)."""
from __future__ import annotations

from kurort_ai.catalog import Program


def content_score(profile: dict, program: Program) -> float:
    goals = set(profile.get("goals") or [])
    codes = {str(c).upper() for c in profile.get("icd10") or []}
    relevance = 2.0 * len(codes & set(program.icd10_indications))
    relevance += 1.0 * len(goals & set(program.goals))
    return relevance + 0.1 * program.rating if relevance > 0 else 0.0


def retrieve(profile: dict, candidates: list[Program], limit: int = 50) -> list[Program]:
    scored = [(content_score(profile, p), p) for p in candidates]
    scored.sort(key=lambda pair: (-pair[0], pair[1].program_id))
    return [p for score, p in scored[:limit] if score > 0.0]

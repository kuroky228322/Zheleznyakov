"""П6: объяснения. LLM выключена по умолчанию (feature flag), шаблонный fallback."""
from __future__ import annotations

BANNED = (
    "ставлю диагноз",
    "диагноз:",
    "назначаю",
    "гарантирую излечение",
    "отмените препарат",
    "принимайте препарат",
)
DISCLAIMER = "Рекомендация носит информационный характер; окончательное решение принимает врач."


def template_explanation(title: str, reasons: list[dict], sources: list[str]) -> str:
    drivers = ", ".join(r["feature"] for r in reasons[:3]) or "профиль анкеты"
    refs = "; ".join(sources) or "источники не указаны"
    return f"Программа «{title}» выбрана по факторам: {drivers}. Источники: {refs}. {DISCLAIMER}"


def guardrails(text: str, sources: list[str]) -> dict:
    violations = []
    lowered = text.lower()
    for phrase in BANNED:
        if phrase in lowered:
            violations.append("medical_advice:" + phrase)
    if not sources:
        violations.append("no_sources")
    if len(text.strip()) < 20:
        violations.append("too_short")
    return {"ok": not violations, "violations": violations, "text": text}

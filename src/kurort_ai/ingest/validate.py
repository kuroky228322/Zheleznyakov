"""П1/П3: валидация входа и защита от утечек целевой информации (ТЗ 8.3, 9.1)."""
from __future__ import annotations

import re
from collections.abc import Iterable

ICD10_RE = re.compile(r"^[A-Z][0-9]{2}(\.[0-9]{1,2})?$")
LEAKAGE_FIELDS = frozenset(
    {"stay_completed", "payment_status", "cancel_date", "no_show", "refund_amount"}
)
REQUIRED = ("age", "sex")


def validate_profile(profile: dict) -> list[str]:
    errors: list[str] = []
    for field in REQUIRED:
        if field not in profile:
            errors.append("missing_required:" + field)
    age = profile.get("age")
    if not isinstance(age, int) or isinstance(age, bool) or not 0 < age < 120:
        errors.append("invalid_age")
    if profile.get("sex") not in ("M", "F"):
        errors.append("invalid_sex")
    for code in profile.get("icd10") or []:
        if not ICD10_RE.match(str(code)):
            errors.append("invalid_icd10:" + str(code))
    if profile.get("pregnant") and profile.get("sex") != "F":
        errors.append("inconsistent_pregnancy")
    budget = profile.get("budget_rub")
    if budget is not None and budget <= 0:
        errors.append("invalid_budget")
    return errors


def assert_no_leakage(feature_names: Iterable[str]) -> None:
    bad = sorted(LEAKAGE_FIELDS.intersection(set(feature_names)))
    if bad:
        raise ValueError("leakage_detected: " + ", ".join(bad))

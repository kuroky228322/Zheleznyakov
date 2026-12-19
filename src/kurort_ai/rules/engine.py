"""П5: детерминированный скрининг. Fail-closed: неизвестная процедура -> restricted."""
from __future__ import annotations

from collections.abc import Iterable

from kurort_ai.catalog import Program
from kurort_ai.rules import ontology

SEVERITY_ORDER = {"allowed": 0, "restricted": 1, "forbidden": 2}


def _matches(code: str, prefixes: Iterable[str]) -> bool:
    return any(code.startswith(prefix) for prefix in prefixes)


def check_program(profile: dict, program: Program) -> dict:
    codes = [str(c).upper() for c in profile.get("icd10") or []]
    age = int(profile.get("age") or 0)
    pregnant = bool(profile.get("pregnant"))
    bmi_value = float(profile.get("bmi") or 0)
    findings: list[dict] = []
    for proc in program.procedures:
        if proc not in ontology.KNOWN_PROCEDURES:
            findings.append(
                {"rule_id": "R-UNK-001", "procedure": proc, "severity": "restricted",
                 "note": "Процедуры нет в онтологии: требуется вердикт врача"}
            )
            continue
        for code in codes:
            if _matches(code, ontology.PROCEDURE_CONTRAINDICATIONS.get(proc, ())):
                findings.append(
                    {"rule_id": "R-CI-" + proc + "-" + code, "procedure": proc, "icd10": code,
                     "severity": "forbidden", "note": "Противопоказание по перечню"}
                )
        if pregnant and proc in ontology.PREGNANCY_FORBIDDEN:
            findings.append(
                {"rule_id": "R-PREG-" + proc, "procedure": proc, "severity": "forbidden",
                 "note": "Противопоказано при беременности"}
            )
    if program.adult_only and age < 18:
        findings.append(
            {"rule_id": "R-AGE-018", "severity": "forbidden", "note": "Программа только для взрослых"}
        )
    high_risk = age >= ontology.HIGH_INTENSITY_MAX_AGE or bmi_value >= ontology.HIGH_INTENSITY_MAX_BMI
    if program.intensity == "high" and high_risk:
        findings.append(
            {"rule_id": "R-INT-001", "severity": "restricted",
             "note": "Высокая интенсивность: нужен допуск врача"}
        )
    status = "allowed"
    for finding in findings:
        if SEVERITY_ORDER[finding["severity"]] > SEVERITY_ORDER[status]:
            status = finding["severity"]
    return {
        "program_id": program.program_id,
        "status": status,
        "findings": findings,
        "requires_physician": status != "allowed",
        "ontology_version": ontology.ONTOLOGY_VERSION,
    }


def screen(profile: dict, catalog: list[Program]) -> dict:
    checks = {p.program_id: check_program(profile, p) for p in catalog}
    allowed = [p for p in catalog if checks[p.program_id]["status"] != "forbidden"]
    return {
        "checks": checks,
        "allowed": allowed,
        "excluded": [pid for pid, check in checks.items() if check["status"] == "forbidden"],
    }

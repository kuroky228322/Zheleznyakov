from kurort_ai.catalog import Program, load_catalog
from kurort_ai.rules.engine import check_program, screen


def test_hypertension_blocks_mud_therapy():
    catalog = {p.program_id: p for p in load_catalog()}
    result = check_program({"age": 60, "sex": "M", "icd10": ["I10"]}, catalog["PRG-018"])
    assert result["status"] == "forbidden" and result["requires_physician"]


def test_screen_excludes_forbidden_only():
    out = screen({"age": 60, "sex": "M", "icd10": ["I10"]}, load_catalog())
    assert "PRG-018" in out["excluded"] and "PRG-031" in out["excluded"]
    assert all(p.program_id not in out["excluded"] for p in out["allowed"])


def test_pregnancy_and_age_and_intensity():
    sauna = Program("X1", "t", 1000, 7, (), (), ("sauna",), "high", True, 4.0)
    assert check_program({"age": 30, "sex": "F", "pregnant": True}, sauna)["status"] == "forbidden"
    assert check_program({"age": 10, "sex": "M"}, sauna)["status"] == "forbidden"
    assert check_program({"age": 75, "sex": "M"}, sauna)["status"] == "restricted"


def test_unknown_procedure_fail_closed():
    unknown = Program("X2", "t", 1000, 7, (), (), ("quantum_therapy",), "low", False, 4.0)
    result = check_program({"age": 40, "sex": "F"}, unknown)
    assert result["status"] == "restricted" and result["findings"][0]["rule_id"] == "R-UNK-001"

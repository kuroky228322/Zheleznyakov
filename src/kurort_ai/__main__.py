"""Демо-вызов пайплайна: python -m kurort_ai."""
from __future__ import annotations

import json

from kurort_ai.serving.orchestrator import recommend

DEMO = {
    "request_id": "demo-1",
    "profile": {"age": 54, "sex": "M", "bmi": 31.2, "icd10": ["I10", "M42"],
                "goals": ["rehabilitation"], "budget_rub": 90000, "duration_days": 14},
    "context": {"channel": "web", "booking": True, "lead_time_days": 45, "prepayment_share": 0.3},
    "options": {"top_n": 3},
}


def main() -> None:
    print(json.dumps(recommend(DEMO), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

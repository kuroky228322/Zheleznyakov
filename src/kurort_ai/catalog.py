"""П2: каталог программ (в проде — из АИС санатория, здесь — фикстура)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

RESOURCE = Path(__file__).parent / "resources" / "programs.json"


@dataclass(frozen=True)
class Program:
    program_id: str
    title: str
    price_rub: int
    duration_days: int
    goals: tuple[str, ...]
    icd10_indications: tuple[str, ...]
    procedures: tuple[str, ...]
    intensity: str
    adult_only: bool
    rating: float


def load_catalog(path: Path | None = None) -> list[Program]:
    raw = json.loads((path or RESOURCE).read_text(encoding="utf-8"))
    programs = [
        Program(
            program_id=item["program_id"],
            title=item["title"],
            price_rub=int(item["price_rub"]),
            duration_days=int(item["duration_days"]),
            goals=tuple(item["goals"]),
            icd10_indications=tuple(item["icd10_indications"]),
            procedures=tuple(item["procedures"]),
            intensity=item["intensity"],
            adult_only=bool(item["adult_only"]),
            rating=float(item["rating"]),
        )
        for item in raw
    ]
    return sorted(programs, key=lambda p: p.program_id)

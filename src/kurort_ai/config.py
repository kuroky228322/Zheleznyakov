"""П9: конфигурация и feature-flags (dev/stage/prod)."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    env: str = "dev"
    llm_enabled: bool = False
    bandit_enabled: bool = False
    no_show_threshold: float = 0.35
    top_n: int = 5

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            env=os.getenv("KURORT_ENV", "dev"),
            llm_enabled=os.getenv("KURORT_LLM_ENABLED", "0") == "1",
            bandit_enabled=os.getenv("KURORT_BANDIT_ENABLED", "0") == "1",
            no_show_threshold=float(os.getenv("KURORT_NOSHOW_THRESHOLD", "0.35")),
            top_n=int(os.getenv("KURORT_TOP_N", "5")),
        )

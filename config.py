from __future__ import annotations

from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
PROFILE_DIR = BASE_DIR / ".pw_profile"
STATE_FILE = BASE_DIR / "state.json"


class MasterResume(BaseModel):
    skills: list[str] = Field(
        default_factory=lambda: [
            "TypeScript",
            "React",
            "Next.js",
            "Node.js",
            "Tailwind CSS",
        ]
    )
    experience_years: float = 5.4
    notice_period: str = "30 Days (Negotiable)"
    expected_ctc: str = "42 LPA / $140k Remote"


class TargetingConfig(BaseModel):
    bangalore_hybrid_onsite: bool = True
    outside_india_visa_or_remote: bool = True
    big_jobs_min_match: int = 85
    automation_mode: Literal["full_auto", "one_click_approve"] = "one_click_approve"


class SafetyLimits(BaseModel):
    daily_applications_max: int = 30
    linkedin_connections_max: int = 25
    linkedin_dms_max: int = 40
    linkedin_easy_apply_max: int = 30
    min_delay_sec: float = 2.0
    max_delay_sec: float = 5.0


class AppConfig(BaseModel):
    resume: MasterResume = Field(default_factory=MasterResume)
    targeting: TargetingConfig = Field(default_factory=TargetingConfig)
    limits: SafetyLimits = Field(default_factory=SafetyLimits)

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

@dataclass
class Job:
    title: str
    company: str
    location: str
    description: str
    source: str
    url: str = ""
    posted_at: str = ""
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    role_family: str = ""
    seniority: str = ""
    keywords: List[str] = field(default_factory=list)

@dataclass
class MatchReport:
    match_score: int
    matched_keywords: List[str]
    missing_keywords: List[str]
    red_flags: List[str]
    ats_notes: List[str]
    recruiter_notes: List[str]
    rewritten_experience: str
    scroll_stop_sections: str

@dataclass
class ApplicationRecord:
    date_found: str
    company: str
    role: str
    role_family: str
    location: str
    source: str
    apply_link: str
    match_score: int
    priority: str
    status: str = "Found"
    resume_version: str = ""
    top_keywords: str = ""
    missing_keywords: str = ""
    red_flags: str = ""
    referral_target: str = ""
    cold_message: str = ""
    referral_sent_date: str = ""
    applied_date: str = ""
    follow_up_date: str = ""
    notes: str = ""

    @classmethod
    def today(cls, **kwargs):
        return cls(date_found=datetime.now().date().isoformat(), **kwargs)

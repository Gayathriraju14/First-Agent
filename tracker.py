from __future__ import annotations
import csv
from pathlib import Path
from typing import Iterable
import pandas as pd
from .models import ApplicationRecord

COLUMNS = [
    "Date Found", "Company", "Role", "Role Family", "Location", "Source", "Apply Link", "Deadline",
    "Match Score", "Priority", "Status", "Resume Version", "Top Keywords", "Missing Keywords", "Red Flags",
    "Referral Target", "Cold Message", "Referral Sent Date", "Applied Date", "Follow-up Date", "Notes"
]

TRACKER_PATH = Path("data/applications.csv")

def ensure_tracker(path: Path = TRACKER_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        pd.DataFrame(columns=COLUMNS).to_csv(path, index=False)

def load_tracker(path: Path = TRACKER_PATH) -> pd.DataFrame:
    ensure_tracker(path)
    return pd.read_csv(path)

def append_records(records: Iterable[ApplicationRecord], path: Path = TRACKER_PATH) -> int:
    ensure_tracker(path)
    rows = []
    existing = load_tracker(path)
    existing_keys = set(
        zip(
            existing.get("Company", pd.Series(dtype=str)).astype(str).str.lower(),
            existing.get("Role", pd.Series(dtype=str)).astype(str).str.lower(),
            existing.get("Apply Link", pd.Series(dtype=str)).astype(str).str.lower(),
        )
    )
    for r in records:
        key = (r.company.lower(), r.role.lower(), r.apply_link.lower())
        if key in existing_keys:
            continue
        rows.append({
            "Date Found": r.date_found,
            "Company": r.company,
            "Role": r.role,
            "Role Family": r.role_family,
            "Location": r.location,
            "Source": r.source,
            "Apply Link": r.apply_link,
            "Deadline": "",
            "Match Score": r.match_score,
            "Priority": r.priority,
            "Status": r.status,
            "Resume Version": r.resume_version,
            "Top Keywords": r.top_keywords,
            "Missing Keywords": r.missing_keywords,
            "Red Flags": r.red_flags,
            "Referral Target": r.referral_target,
            "Cold Message": r.cold_message,
            "Referral Sent Date": r.referral_sent_date,
            "Applied Date": r.applied_date,
            "Follow-up Date": r.follow_up_date,
            "Notes": r.notes,
        })
        existing_keys.add(key)
    if rows:
        pd.concat([existing, pd.DataFrame(rows)], ignore_index=True).to_csv(path, index=False)
    return len(rows)

def priority_from_score(score: int) -> str:
    if score >= 80:
        return "High"
    if score >= 65:
        return "Medium"
    return "Low"

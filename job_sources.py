from __future__ import annotations
import html
import os
import re
from typing import List
import requests
from .config import settings
from .models import Job
from .keywords import infer_role_family, infer_seniority, clean_text

TARGET_QUERIES = [
    "junior data analyst",
    "graduate data analyst",
    "junior data scientist",
    "data science intern",
    "machine learning intern",
    "ai intern",
    "junior data engineer",
    "graduate data engineer",
]

EXCLUDE_SENIOR = ["senior", "principal", "staff", "lead", "manager", "director", "head of"]
INCLUDE_ENTRY = ["junior", "graduate", "intern", "internship", "entry", "associate", "trainee", "0-2", "0 to 2"]

def strip_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return html.unescape(re.sub(r"\s+", " ", text)).strip()

def is_target_job(job: Job) -> bool:
    blob = clean_text(" ".join([job.title, job.description, job.location]))
    has_domain = any(term in blob for term in ["data", "machine learning", "ml", "ai", "analytics", "python", "sql"])
    too_senior = any(term in blob for term in EXCLUDE_SENIOR) and not any(term in blob for term in INCLUDE_ENTRY)
    return has_domain and not too_senior

def fetch_adzuna_jobs(max_pages: int = 1, results_per_page: int = 20) -> List[Job]:
    if not settings.adzuna_app_id or not settings.adzuna_app_key:
        return []
    jobs: List[Job] = []
    for query in TARGET_QUERIES:
        for page in range(1, max_pages + 1):
            url = f"https://api.adzuna.com/v1/api/jobs/{settings.adzuna_country}/search/{page}"
            params = {
                "app_id": settings.adzuna_app_id,
                "app_key": settings.adzuna_app_key,
                "results_per_page": results_per_page,
                "what": query,
                "where": settings.target_location,
                "content-type": "application/json",
            }
            try:
                r = requests.get(url, params=params, timeout=20)
                r.raise_for_status()
                payload = r.json()
                for item in payload.get("results", []):
                    location = item.get("location", {}).get("display_name", "")
                    company = item.get("company", {}).get("display_name", "Unknown Company")
                    desc = strip_html(item.get("description", ""))
                    title = item.get("title", "Untitled")
                    job = Job(
                        title=title,
                        company=company,
                        location=location,
                        description=desc,
                        source="Adzuna",
                        url=item.get("redirect_url", ""),
                        posted_at=item.get("created", ""),
                        salary_min=item.get("salary_min"),
                        salary_max=item.get("salary_max"),
                    )
                    job.role_family = infer_role_family(title + " " + desc)
                    job.seniority = infer_seniority(title + " " + desc)
                    if is_target_job(job):
                        jobs.append(job)
            except Exception:
                continue
    return dedupe_jobs(jobs)

def fetch_arbeitnow_jobs(limit: int = 50) -> List[Job]:
    # Arbeitnow is mostly Europe-focused, but useful for remote AI/data roles.
    url = "https://www.arbeitnow.com/api/job-board-api"
    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        data = r.json().get("data", [])[:limit]
    except Exception:
        return []
    jobs = []
    for item in data:
        desc = strip_html(item.get("description", ""))
        title = item.get("title", "Untitled")
        job = Job(
            title=title,
            company=item.get("company_name", "Unknown Company"),
            location=item.get("location", "Remote" if item.get("remote") else ""),
            description=desc,
            source="Arbeitnow",
            url=item.get("url", ""),
            posted_at=str(item.get("created_at", "")),
        )
        job.role_family = infer_role_family(title + " " + desc)
        job.seniority = infer_seniority(title + " " + desc)
        if is_target_job(job):
            jobs.append(job)
    return dedupe_jobs(jobs)

def fetch_remotive_jobs(limit: int = 50) -> List[Job]:
    url = "https://remotive.com/api/remote-jobs"
    params = {"search": "data python machine learning"}
    try:
        r = requests.get(url, params=params, timeout=20)
        r.raise_for_status()
        data = r.json().get("jobs", [])[:limit]
    except Exception:
        return []
    jobs = []
    for item in data:
        desc = strip_html(item.get("description", ""))
        title = item.get("title", "Untitled")
        job = Job(
            title=title,
            company=item.get("company_name", "Unknown Company"),
            location=item.get("candidate_required_location", "Remote"),
            description=desc,
            source="Remotive",
            url=item.get("url", ""),
            posted_at=item.get("publication_date", ""),
        )
        job.role_family = infer_role_family(title + " " + desc)
        job.seniority = infer_seniority(title + " " + desc)
        if is_target_job(job):
            jobs.append(job)
    return dedupe_jobs(jobs)

def dedupe_jobs(jobs: List[Job]) -> List[Job]:
    seen = set()
    unique = []
    for job in jobs:
        key = (job.company.lower(), job.title.lower(), job.location.lower(), job.url.lower())
        if key not in seen:
            unique.append(job)
            seen.add(key)
    return unique

def fetch_all_jobs() -> List[Job]:
    jobs = []
    jobs.extend(fetch_adzuna_jobs())
    jobs.extend(fetch_arbeitnow_jobs())
    jobs.extend(fetch_remotive_jobs())
    return dedupe_jobs(jobs)

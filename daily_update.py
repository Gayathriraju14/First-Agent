from pathlib import Path
from src.ats import score_resume, matched_keywords, find_missing_keywords, red_flags
from src.job_sources import fetch_all_jobs
from src.models import ApplicationRecord
from src.referral import generate_referral_message
from src.tracker import append_records, priority_from_score

BASE_RESUME_PATH = Path("data/resume_base.txt")

def main() -> None:
    resume_text = BASE_RESUME_PATH.read_text(encoding="utf-8")
    jobs = fetch_all_jobs()
    records = []
    for job in jobs:
        score = score_resume(resume_text, job.description)
        records.append(ApplicationRecord.today(
            company=job.company,
            role=job.title,
            role_family=job.role_family,
            location=job.location,
            source=job.source,
            apply_link=job.url,
            match_score=score,
            priority=priority_from_score(score),
            top_keywords=", ".join(matched_keywords(resume_text, job.description)[:8]),
            missing_keywords=", ".join(find_missing_keywords(resume_text, job.description, limit=5)),
            red_flags=" | ".join(red_flags(resume_text, job.description)),
            referral_target="Employee / Recruiter",
            cold_message=generate_referral_message(job.company, job.title, job.description),
            notes=f"Seniority: {job.seniority}. Review manually before applying.",
        ))
    added = append_records(records)
    print(f"Fetched {len(jobs)} target jobs. Added {added} new tracker rows.")

if __name__ == "__main__":
    main()

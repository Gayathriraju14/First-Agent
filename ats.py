from typing import List
from .keywords import clean_text, extract_keywords, missing_terms

WEIGHTED_TERMS = {
    "python": 6, "sql": 6, "machine learning": 6, "data cleaning": 5, "pandas": 5, "scikit-learn": 5,
    "statistics": 4, "dashboard": 4, "power bi": 4, "tableau": 4, "etl": 5, "airflow": 4,
    "spark": 4, "aws": 3, "azure": 3, "gcp": 3, "git": 3, "api": 3, "model evaluation": 5,
    "cross-validation": 4, "xgboost": 4, "feature engineering": 4, "stakeholder": 3, "documentation": 3,
    "llm": 5, "rag": 5, "embeddings": 4
}

VAGUE_WORDS = ["helped", "worked on", "responsible for", "involved in", "assisted", "various", "stuff", "things"]

TECH_ROLE_TERMS = ["data", "python", "sql", "machine learning", "analytics", "dashboard", "pipeline", "model", "cloud"]

def score_resume(resume_text: str, job_description: str) -> int:
    resume = clean_text(resume_text)
    jd = clean_text(job_description)
    jd_keywords = extract_keywords(jd, max_terms=40)
    if not jd_keywords:
        return 50

    possible = 0
    earned = 0
    for kw in jd_keywords:
        weight = WEIGHTED_TERMS.get(kw, 2)
        possible += weight
        if kw in resume:
            earned += weight

    # Formatting/credibility bonus.
    if any(char.isdigit() for char in resume):
        earned += 5
    if "project" in resume and ("python" in resume or "sql" in resume):
        earned += 5
    if "master" in resume or "university" in resume:
        earned += 4

    possible += 14
    score = round((earned / max(possible, 1)) * 100)
    return max(0, min(100, score))

def matched_keywords(resume_text: str, job_description: str) -> List[str]:
    resume = clean_text(resume_text)
    return [kw for kw in extract_keywords(job_description, max_terms=25) if kw in resume]

def find_missing_keywords(resume_text: str, job_description: str, limit: int = 5) -> List[str]:
    return missing_terms(resume_text, extract_keywords(job_description, max_terms=25), limit=limit)

def red_flags(resume_text: str, job_description: str) -> List[str]:
    resume = clean_text(resume_text)
    jd = clean_text(job_description)
    flags = []

    if sum(1 for term in TECH_ROLE_TERMS if term in resume) < 4:
        flags.append("Tech relevance is not obvious in the first 10 seconds; recruiter may see a generic resume.")
    if not any(ch.isdigit() for ch in resume):
        flags.append("Experience bullets lack numbers, scale, tools, or measurable impact.")
    if any(word in resume for word in VAGUE_WORDS):
        flags.append("Some bullets use vague phrasing instead of clear action + tool + result.")
    if "retail" in resume and "data" in jd and resume.find("retail") < resume.find("python") if "python" in resume else True:
        flags.append("Non-tech experience may appear before the strongest data/AI evidence.")
    if "senior" in jd and "junior" in resume:
        flags.append("Seniority mismatch: JD may be above entry level unless project depth is strongly positioned.")

    return flags[:3] or [
        "No severe red flag found, but bullets still need sharper quantified impact.",
        "Make the target title match the job title more directly.",
        "Move the most relevant project closer to the top for technical roles."
    ]

def ats_notes(resume_text: str, job_description: str) -> List[str]:
    missing = find_missing_keywords(resume_text, job_description, limit=8)
    notes = []
    notes.append("Use a single-column resume with standard headings: Summary, Skills, Experience, Projects, Education.")
    notes.append("Mirror the job title in the target title only when truthful, e.g. Junior Data Analyst or Data Science Intern.")
    if missing:
        notes.append("Add missing keywords naturally in Skills, Project bullets, and Experience bullets: " + ", ".join(missing[:5]) + ".")
    notes.append("Avoid tables, text boxes, icons, skill bars, and heavy graphics for ATS upload.")
    return notes

def recruiter_notes(resume_text: str, job_description: str) -> List[str]:
    score = score_resume(resume_text, job_description)
    if score >= 80:
        verdict = "Strong enough to apply after tailoring the top third of the resume."
    elif score >= 65:
        verdict = "Apply only after adding missing JD keywords and quantifying 2-3 bullets."
    else:
        verdict = "Too generic right now; tailor projects and skills before applying."
    return [
        verdict,
        "Recruiter will scan target title, latest experience, tools, and project impact before reading details.",
        "Your best angle is QA + data + ML coursework: testing discipline, Python/SQL, model evaluation, and documentation."
    ]

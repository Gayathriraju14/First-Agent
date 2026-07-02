import re
from collections import Counter
from typing import Iterable, List, Tuple

STOPWORDS = {
    "and", "or", "the", "a", "an", "to", "of", "in", "for", "with", "on", "by", "as", "is", "are", "be", "will",
    "you", "your", "our", "we", "this", "that", "from", "at", "role", "work", "team", "business", "company",
    "experience", "skills", "knowledge", "ability", "using", "including", "across", "support", "junior", "entry", "level"
}

TECH_TERMS = {
    "python", "sql", "pandas", "numpy", "scikit-learn", "sklearn", "machine learning", "ml", "ai", "data science",
    "data engineering", "etl", "elt", "airflow", "spark", "kafka", "snowflake", "dbt", "aws", "azure", "gcp",
    "power bi", "tableau", "excel", "dashboard", "dashboards", "analytics", "statistics", "regression", "classification",
    "clustering", "nlp", "llm", "rag", "embeddings", "vector database", "apis", "api", "git", "github", "docker",
    "model evaluation", "cross-validation", "roc auc", "f1", "xgboost", "feature engineering", "data cleaning",
    "data visualization", "visualisation", "stakeholder", "documentation", "automation", "testing", "postman",
    "selenium", "jenkins", "ci/cd", "cloud", "database", "data pipeline", "pipelines"
}

ROLE_FAMILY_RULES = {
    "AI/ML": ["machine learning", "ml", "ai", "llm", "rag", "model", "classification", "xgboost", "nlp"],
    "Data Science": ["data scientist", "statistics", "experiment", "model evaluation", "feature engineering"],
    "Data Analyst": ["dashboard", "analytics", "excel", "power bi", "tableau", "sql", "reporting"],
    "Data Engineering": ["etl", "elt", "pipeline", "airflow", "spark", "kafka", "snowflake", "dbt", "warehouse"]
}

SENIORITY_BLOCKLIST = ["senior", "principal", "staff", "lead", "manager", "director", "head of", "10+ years", "8+ years", "5+ years"]
SENIORITY_ALLOWLIST = ["junior", "entry level", "entry-level", "graduate", "intern", "internship", "associate", "trainee", "0-2 years", "0-1 years", "1+ years"]

def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()

def tokenize(text: str) -> List[str]:
    text = clean_text(text)
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#./-]{1,}", text)
    return [t for t in tokens if t not in STOPWORDS and len(t) > 2]

def extract_keywords(text: str, max_terms: int = 25) -> List[str]:
    cleaned = clean_text(text)
    found = []
    for term in sorted(TECH_TERMS, key=len, reverse=True):
        if term in cleaned:
            found.append(term)
    unigram_counts = Counter(tokenize(text))
    generic = [term for term, _ in unigram_counts.most_common(40) if term not in found and term not in STOPWORDS]
    keywords = []
    for term in found + generic:
        if term not in keywords:
            keywords.append(term)
    return keywords[:max_terms]

def infer_role_family(text: str) -> str:
    cleaned = clean_text(text)
    scores = {}
    for family, terms in ROLE_FAMILY_RULES.items():
        scores[family] = sum(1 for t in terms if t in cleaned)
    best = max(scores.items(), key=lambda item: item[1])
    return best[0] if best[1] > 0 else "General Tech/Data"

def infer_seniority(text: str) -> str:
    cleaned = clean_text(text)
    allowed = any(t in cleaned for t in SENIORITY_ALLOWLIST)
    blocked = any(t in cleaned for t in SENIORITY_BLOCKLIST)
    if allowed and not blocked:
        return "Entry-level fit"
    if allowed and blocked:
        return "Mixed seniority signals"
    if blocked:
        return "Likely too senior"
    return "Unknown / needs review"

def missing_terms(resume_text: str, job_keywords: Iterable[str], limit: int = 5) -> List[str]:
    resume = clean_text(resume_text)
    missing = [k for k in job_keywords if k.lower() not in resume]
    return missing[:limit]

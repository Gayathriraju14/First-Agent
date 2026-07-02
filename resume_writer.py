from __future__ import annotations
from typing import List
from .ats import find_missing_keywords
from .keywords import extract_keywords
from .llm import call_llm

FALLBACK_EXPERIENCE = """
Softlabs, Intern | Jul 2025 - Present
- Improved ERP workflow clarity and testing handover quality as measured by reusable documentation across HR, leave, shift, attendance, organisation, and role-based access modules by mapping screens, user flows, validation points, and expected system behaviour.
- Strengthened product release validation as measured by clearer defect reproduction and business-user documentation by collaborating with business analysts and testers to review changes, test scenarios, and document GRAPE ERP workflows.
- Increased technical-business alignment as measured by structured process notes for multiple ERP modules by translating system behaviour into plain-language documentation for testers, analysts, and users.

Associate Engineer - Quality Assurance | 1 year
- Improved release reliability as measured by completed regression cycles across software releases by executing manual and automated tests using Selenium Java, ReadyAPI, Postman, Jenkins, and SDLC defect reporting workflows.
- Reduced defect ambiguity as measured by clearer issue reproduction steps by validating APIs, UI flows, security, performance, accessibility, and AWS EC2-based test environments.
- Strengthened automation coverage as measured by reusable regression test assets by maintaining Selenium-based tests and supporting CI/CD validation through Jenkins.

Heart Disease Classification Project, University of Sydney
- Built and evaluated machine-learning classification models as measured by ROC AUC, F1 score, PR AUC, and 10-fold stratified cross-validation by comparing logistic regression, Naive Bayes, decision tree, bagging, AdaBoost, gradient boosting, KNN, and XGBoost.
- Improved model explainability as measured by feature-importance and SHAP analysis by applying PCA, grid search, and performance comparison across baseline and tuned models.
""".strip()

SCROLL_STOP_FALLBACK = """
TARGET TITLE
Junior Data Analyst | Data Science Intern | AI/ML Graduate

SUMMARY
Master of Computer Science student specialising in AI and Data Science with QA engineering experience and hands-on university projects in Python, SQL, machine learning, model evaluation, data cleaning, and technical documentation. Strong fit for entry-level data roles that need someone who can test carefully, analyse messy data, explain results clearly, and learn fast.

CORE SKILLS
Python, SQL, Pandas, NumPy, scikit-learn, data cleaning, EDA, classification models, XGBoost, model evaluation, ROC AUC, F1 score, cross-validation, PCA, SHAP, API testing, Postman, Selenium, Jenkins, AWS EC2, documentation, stakeholder communication.

PROJECT HIGHLIGHT
Heart Disease Classification: Compared multiple ML models using stratified cross-validation, ROC AUC, F1 score, PR AUC, PCA, SHAP, and grid search to identify the strongest predictive approach and explain key risk features.
""".strip()

def rewrite_experience_google_xyz(resume_text: str, job_description: str) -> str:
    missing = find_missing_keywords(resume_text, job_description, limit=8)
    prompt = f"""
Rewrite the candidate's EXPERIENCE and PROJECT bullets for this job using Google XYZ formula.
Formula: Accomplished X as measured by Y by doing Z.
Rules:
- Do not invent employers, dates, degrees, certifications, tools, or fake metrics.
- You may use truthful approximate measures like number of modules, workflows, tools, or model metrics only if supported by resume content.
- Include these missing keywords naturally where honest: {', '.join(missing)}
- Prioritize AI/Data/ML/Data Analyst relevance.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""
    llm = call_llm(prompt)
    if llm and not llm.startswith("LLM call failed"):
        return llm
    return FALLBACK_EXPERIENCE

def rewrite_scroll_stop_sections(resume_text: str, job_description: str) -> str:
    job_keywords = extract_keywords(job_description, max_terms=15)
    prompt = f"""
Act as an ATS filter and a hiring manager reading 200 resumes in one sitting.
1. Name the resume sections likely to be skipped.
2. Rewrite the top-of-resume sections so they stop the scroll.
3. Keep it honest and ATS-friendly.
4. Target job keywords: {', '.join(job_keywords)}

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""
    llm = call_llm(prompt)
    if llm and not llm.startswith("LLM call failed"):
        return llm
    return SCROLL_STOP_FALLBACK

def build_tailored_resume(resume_text: str, job_description: str) -> str:
    return "\n\n".join([
        rewrite_scroll_stop_sections(resume_text, job_description),
        "\nEXPERIENCE / PROJECT BULLETS\n" + rewrite_experience_google_xyz(resume_text, job_description),
    ])

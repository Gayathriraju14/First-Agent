from __future__ import annotations
from .keywords import extract_keywords
from .llm import call_llm

BASE_PROOF = "I’m a Master of Computer Science student at the University of Sydney specialising in AI and Data Science, with QA engineering experience and Python/SQL/ML project work."

def generate_referral_message(company: str, role: str, job_description: str, recipient_type: str = "employee") -> str:
    keywords = extract_keywords(job_description, max_terms=8)
    prompt = f"""
Write a short referral cold message for a {recipient_type} at {company}.
Role: {role}
Candidate proof: {BASE_PROOF}
Job keywords: {', '.join(keywords)}
Rules: 80-120 words, warm but not desperate, no em dashes, no fake familiarity, clear referral ask.
"""
    llm = call_llm(prompt)
    if llm and not llm.startswith("LLM call failed"):
        return llm
    hook = f"I noticed {company} is hiring for {role}, and the role aligns with my Python, SQL, QA, documentation, and ML project background."
    if keywords:
        hook += f" The keywords that stood out to me were {', '.join(keywords[:4])}."
    return (
        f"Hi, I’m Gayathri Raju. {hook} {BASE_PROOF} "
        f"I’m not asking you to over-sell me, but if you think my background is relevant, would you be open to referring me or pointing me to the right hiring contact? "
        f"I’m happy to send my tailored resume and a short summary of why I fit the role. Thanks."
    )

from __future__ import annotations
from typing import Optional
from .config import settings

SYSTEM_RECRUITER = """You are a strict senior technical recruiter and ATS resume editor.
Be direct. Do not invent experience. Rewrite only using evidence from the resume.
Use concise, ATS-friendly language.
"""

def call_llm(prompt: str, system: str = SYSTEM_RECRUITER) -> Optional[str]:
    if not settings.openai_api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        return f"LLM call failed, using fallback. Error: {exc}"

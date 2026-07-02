# JobAgent Pro

A runnable MVP AI job-hunt agent for junior and entry-level AI, Data Science, ML, Data Analyst, and Data Engineering roles.

This is not a LinkedIn clone and it does not scrape LinkedIn. It is a custom job portal and resume/recruiter agent that can use legal job APIs, pasted job descriptions, and manual application tracking.

## What it does

- Fetches junior/entry-level jobs from supported public job APIs where configured.
- Filters roles for AI, ML, Data Science, Data Analyst, and Data Engineering.
- Extracts job keywords from each JD.
- Scores your resume against a job description out of 100.
- Identifies missing keywords and fast recruiter red flags.
- Rewrites your experience bullets using the Google XYZ formula:
  - Accomplished X as measured by Y by doing Z.
- Acts as an ATS filter and hiring manager.
- Generates customized referral/cold messages.
- Saves tracked applications to CSV.
- Produces a safe application pack instead of blindly submitting applications.

## Why it does not fully auto-apply

Auto-submitting applications without review is risky. It can create weak, duplicated, or inaccurate applications and may violate company or job-board terms. This agent prepares the application package and tracks progress. You approve and submit.

## Quick start

```bash
cd jobagent_pro
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Open the local URL shown by Streamlit.

## Optional API keys

The app works without API keys using pasted job descriptions and fallback scoring. For richer job search and LLM rewriting, add keys to `.env`.

```bash
OPENAI_API_KEY=your_key_here
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
ADZUNA_COUNTRY=au
```

## Daily update

Run:

```bash
python daily_update.py
```

This fetches jobs, scores them, and appends tracker-ready rows to `data/applications.csv`.

For automated local daily runs, add this to cron on macOS/Linux:

```cron
0 8 * * * cd /path/to/jobagent_pro && /path/to/jobagent_pro/.venv/bin/python daily_update.py
```

## Project structure

```text
jobagent_pro/
  app.py
  daily_update.py
  requirements.txt
  .env.example
  src/
    ats.py
    config.py
    job_sources.py
    keywords.py
    llm.py
    models.py
    referral.py
    resume_writer.py
    tracker.py
  data/
    resume_base.txt
    applications.csv
    sample_job_description.txt
```

## Best workflow

1. Add/paste a job description.
2. Run Resume Analyzer.
3. Review match score, missing keywords, and red flags.
4. Generate rewritten experience bullets.
5. Save the tailored resume version.
6. Generate referral message.
7. Apply manually using the external company link.
8. Update the tracker.


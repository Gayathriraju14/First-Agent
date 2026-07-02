from pathlib import Path
import pandas as pd
import streamlit as st

from src.ats import score_resume, matched_keywords, find_missing_keywords, red_flags, ats_notes, recruiter_notes
from src.job_sources import fetch_all_jobs
from src.keywords import extract_keywords, infer_role_family, infer_seniority
from src.referral import generate_referral_message
from src.resume_writer import rewrite_experience_google_xyz, rewrite_scroll_stop_sections, build_tailored_resume
from src.tracker import load_tracker, append_records, priority_from_score
from src.models import ApplicationRecord, Job

BASE_RESUME_PATH = Path("data/resume_base.txt")
SAMPLE_JD_PATH = Path("data/sample_job_description.txt")

st.set_page_config(page_title="JobAgent Pro", page_icon="🧠", layout="wide")

st.title("🧠 JobAgent Pro")
st.caption("AI job-hunt co-pilot for junior AI, Data Science, ML, Data Analyst, and Data Engineering roles.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Go to", [
        "Dashboard", "Job Feed", "Resume Analyzer", "Resume Builder", "Recruiter Mode", "Applications Tracker", "Referral Generator", "Settings"
    ])
    st.divider()
    st.warning("Safe mode: this app prepares applications but does not auto-submit them.")


def get_resume_text() -> str:
    if BASE_RESUME_PATH.exists():
        return BASE_RESUME_PATH.read_text(encoding="utf-8")
    return ""


def save_resume_text(text: str) -> None:
    BASE_RESUME_PATH.write_text(text, encoding="utf-8")


def analyze(resume_text: str, jd: str):
    return {
        "score": score_resume(resume_text, jd),
        "matched": matched_keywords(resume_text, jd),
        "missing": find_missing_keywords(resume_text, jd, limit=5),
        "flags": red_flags(resume_text, jd),
        "ats": ats_notes(resume_text, jd),
        "recruiter": recruiter_notes(resume_text, jd),
    }

if page == "Dashboard":
    df = load_tracker()
    total = len(df)
    applied = int((df.get("Status", pd.Series(dtype=str)) == "Applied").sum()) if total else 0
    ready = int((df.get("Status", pd.Series(dtype=str)) == "Ready to Apply").sum()) if total else 0
    interviews = int((df.get("Status", pd.Series(dtype=str)) == "Interview").sum()) if total else 0
    avg_score = round(pd.to_numeric(df.get("Match Score", pd.Series(dtype=float)), errors="coerce").mean(), 1) if total else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Tracked Roles", total)
    c2.metric("Ready to Apply", ready)
    c3.metric("Applied", applied)
    c4.metric("Interviews", interviews)
    c5.metric("Avg Match", avg_score)

    st.subheader("Action Queue")
    if total:
        action_df = df.sort_values(by="Match Score", ascending=False).head(10)
        st.dataframe(action_df[["Company", "Role", "Location", "Match Score", "Priority", "Status", "Missing Keywords", "Apply Link"]], use_container_width=True)
    else:
        st.info("No applications tracked yet. Add a pasted JD in Resume Analyzer or fetch jobs in Job Feed.")

elif page == "Job Feed":
    st.subheader("Find target jobs")
    st.write("Fetches from configured APIs. Adzuna needs API keys. Arbeitnow and Remotive may return global/remote jobs.")
    if st.button("Fetch jobs now"):
        with st.spinner("Fetching and filtering target jobs..."):
            jobs = fetch_all_jobs()
        st.success(f"Found {len(jobs)} filtered jobs.")
        resume_text = get_resume_text()
        records = []
        for job in jobs:
            s = score_resume(resume_text, job.description)
            with st.expander(f"{job.title} | {job.company} | {s}/100"):
                st.write(f"Location: {job.location}")
                st.write(f"Source: {job.source}")
                st.write(f"Seniority: {job.seniority}")
                st.write(f"Role family: {job.role_family}")
                st.write(f"Apply link: {job.url}")
                st.write(job.description[:1200] + "...")
            records.append(ApplicationRecord.today(
                company=job.company,
                role=job.title,
                role_family=job.role_family,
                location=job.location,
                source=job.source,
                apply_link=job.url,
                match_score=s,
                priority=priority_from_score(s),
                top_keywords=", ".join(matched_keywords(resume_text, job.description)[:8]),
                missing_keywords=", ".join(find_missing_keywords(resume_text, job.description, limit=5)),
                red_flags=" | ".join(red_flags(resume_text, job.description)),
                cold_message=generate_referral_message(job.company, job.title, job.description),
                notes=f"Seniority: {job.seniority}. Review manually before applying.",
            ))
        if jobs and st.button("Save fetched jobs to tracker"):
            added = append_records(records)
            st.success(f"Saved {added} new jobs to tracker.")

    st.divider()
    st.subheader("Add a job manually")
    company = st.text_input("Company")
    title = st.text_input("Role title")
    location = st.text_input("Location", value="Sydney / Remote")
    apply_link = st.text_input("Apply link")
    jd = st.text_area("Paste job description", height=250)
    if st.button("Analyze and save manual job") and company and title and jd:
        resume_text = get_resume_text()
        s = score_resume(resume_text, jd)
        record = ApplicationRecord.today(
            company=company,
            role=title,
            role_family=infer_role_family(title + " " + jd),
            location=location,
            source="Manual",
            apply_link=apply_link,
            match_score=s,
            priority=priority_from_score(s),
            top_keywords=", ".join(matched_keywords(resume_text, jd)[:8]),
            missing_keywords=", ".join(find_missing_keywords(resume_text, jd, limit=5)),
            red_flags=" | ".join(red_flags(resume_text, jd)),
            cold_message=generate_referral_message(company, title, jd),
            notes=f"Seniority: {infer_seniority(title + ' ' + jd)}. Review manually before applying.",
        )
        append_records([record])
        st.success(f"Saved with match score {s}/100.")

elif page == "Resume Analyzer":
    st.subheader("ATS + Recruiter Analysis")
    resume_text = st.text_area("Base resume", value=get_resume_text(), height=300)
    jd_default = SAMPLE_JD_PATH.read_text(encoding="utf-8") if SAMPLE_JD_PATH.exists() else ""
    jd = st.text_area("Job description", value=jd_default, height=300)
    if st.button("Run analysis"):
        save_resume_text(resume_text)
        result = analyze(resume_text, jd)
        st.metric("Match Score", f"{result['score']}/100")
        col1, col2 = st.columns(2)
        with col1:
            st.write("Matched keywords")
            st.write(result["matched"])
            st.write("Top 5 missing keywords")
            st.error(", ".join(result["missing"]) or "No major missing keyword found.")
        with col2:
            st.write("3 red flags")
            for flag in result["flags"]:
                st.warning(flag)
        st.subheader("ATS Notes")
        for note in result["ats"]:
            st.write("- " + note)
        st.subheader("Senior Recruiter Notes")
        for note in result["recruiter"]:
            st.write("- " + note)
        st.subheader("Rewritten Experience: Google XYZ")
        st.text_area("Copy this into your resume", rewrite_experience_google_xyz(resume_text, jd), height=350)
        st.subheader("Scroll-stop sections")
        st.text_area("Top-of-resume rewrite", rewrite_scroll_stop_sections(resume_text, jd), height=300)

elif page == "Resume Builder":
    st.subheader("ATS Resume Builder")
    resume_text = st.text_area("Base resume", value=get_resume_text(), height=300)
    jd = st.text_area("Target job description", value=SAMPLE_JD_PATH.read_text(encoding="utf-8"), height=250)
    if st.button("Generate tailored resume draft"):
        save_resume_text(resume_text)
        tailored = build_tailored_resume(resume_text, jd)
        st.download_button("Download tailored resume text", tailored, file_name="tailored_resume.txt")
        st.text_area("Tailored resume draft", tailored, height=600)

elif page == "Recruiter Mode":
    st.subheader("Act as the senior recruiter for this company")
    company = st.text_input("Company", value="Example Company")
    role = st.text_input("Role", value="Junior Data Scientist")
    resume_text = st.text_area("Resume", value=get_resume_text(), height=250)
    jd = st.text_area("Job description", value=SAMPLE_JD_PATH.read_text(encoding="utf-8"), height=300)
    if st.button("Run recruiter scan"):
        result = analyze(resume_text, jd)
        st.metric("Recruiter Match Score", f"{result['score']}/100")
        st.write(f"**Company angle:** For {company}, position yourself as a careful entry-level {role} candidate with QA discipline, Python/SQL capability, ML coursework, and strong documentation habits.")
        st.write("**What gets skipped:** vague summary, generic skills list, unrelated retail bullets above data projects, unquantified work.")
        st.write("**Fix now:** move target title + technical skills + strongest data project into the first half page.")
        st.write("**Red flags:**")
        for flag in result["flags"]:
            st.warning(flag)

elif page == "Applications Tracker":
    st.subheader("Applications Tracker")
    df = load_tracker()
    edited = st.data_editor(df, use_container_width=True, num_rows="dynamic")
    if st.button("Save tracker edits"):
        edited.to_csv("data/applications.csv", index=False)
        st.success("Tracker saved.")
    st.download_button("Download tracker CSV", edited.to_csv(index=False), file_name="applications.csv")

elif page == "Referral Generator":
    st.subheader("Customized cold referral message")
    company = st.text_input("Company")
    role = st.text_input("Role")
    recipient_type = st.selectbox("Recipient type", ["employee", "recruiter", "hiring manager", "alumni"])
    jd = st.text_area("Job description", height=250)
    if st.button("Generate message") and company and role and jd:
        st.text_area("Referral message", generate_referral_message(company, role, jd, recipient_type), height=220)

elif page == "Settings":
    st.subheader("Base profile and settings")
    resume_text = st.text_area("Base resume profile", value=get_resume_text(), height=500)
    if st.button("Save base resume"):
        save_resume_text(resume_text)
        st.success("Saved base resume profile.")
    st.info("Add API keys in .env. Keep secrets out of GitHub unless using repository secrets.")

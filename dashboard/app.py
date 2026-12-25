
import streamlit as st
import sys
import os
import json
import tempfile
import pandas as pd
from pathlib import Path

# ---------------- PROJECT SETUP ----------------

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agents.cv_agent import extract_docx_text, analyze_cv
from agents.job_agent import search_jobs
from agents.matching_agent import match_jobs
from agents.skill_agent import generate_skill_roadmap
from agents.career_agent import career_counseling


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="SmartJob Advisor V2",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- SESSION STATE ----------------

defaults = {
    "profile": None,
    "jobs": [],
    "matched_jobs": [],
    "roadmap": None,
    "career": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #f4f7fc;
}

[data-testid="stSidebar"] {
    background-color: #101d35;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #173b70;
}

.subtitle {
    font-size: 16px;
    color: #64748b;
}

.section-title {
    color: #173b70;
    font-size: 25px;
    font-weight: 750;
    margin-top: 15px;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e1e8f0;
    box-shadow: 0 3px 12px rgba(20, 50, 90, 0.05);
}

.metric-label {
    color: #64748b;
    font-size: 14px;
}

.metric-value {
    color: #173b70;
    font-size: 29px;
    font-weight: bold;
}

.job-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e1e8f0;
    margin-bottom: 12px;
}

.small-text {
    color: #64748b;
    font-size: 13px;
}

.stButton > button {
    background-color: #2457a7;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 9px 18px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #173b70;
    color: white;
}

div[data-testid="stProgressBar"] > div > div {
    background-color: #2878d0;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HELPER FUNCTIONS ----------------

def show_list(items):
    if not items:
        st.info("No information available.")
        return

    if isinstance(items, str):
        st.write(items)
        return

    if isinstance(items, dict):
        st.json(items)
        return

    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                st.markdown("**" + str(
                    item.get("title") or
                    item.get("name") or
                    item.get("role") or
                    "Details"
                ) + "**")

                for key, value in item.items():
                    if key not in ["title", "name", "role"]:
                        st.write(f"**{key.replace('_', ' ').title()}:** {value}")
            else:
                st.markdown(f"- {item}")


def safe_link(url):
    return (
        isinstance(url, str)
        and url.startswith(("https://", "http://"))
    )


def reset_after_cv():
    st.session_state.jobs = []
    st.session_state.matched_jobs = []
    st.session_state.roadmap = None
    st.session_state.career = None


def metric_card(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def get_report():
    return {
        "candidate_profile": st.session_state.profile,
        "jobs": st.session_state.jobs,
        "matched_jobs": st.session_state.matched_jobs,
        "skill_roadmap": st.session_state.roadmap,
        "career_counseling": st.session_state.career
    }


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("# 🎯 SmartJob")
st.sidebar.caption("AI Career Intelligence Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "CV Analysis",
        "Job Finder",
        "Job Matching",
        "Skill Roadmap",
        "Career Counseling"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### SYSTEM STATUS")

st.sidebar.write(
    "🟢 CV Analyzed" if st.session_state.profile
    else "⚪ CV Not Analyzed"
)

st.sidebar.write(
    f"🔎 Jobs Found: {len(st.session_state.jobs)}"
)

st.sidebar.write(
    f"🎯 Matched Jobs: {len(st.session_state.matched_jobs)}"
)

st.sidebar.divider()
st.sidebar.caption("Powered by Groq AI")


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">🎯 SmartJob Advisor</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your AI-powered career intelligence platform</div>',
    unsafe_allow_html=True
)

st.divider()


# =================================================
# DASHBOARD
# =================================================

if page == "Dashboard":

    st.markdown("## Welcome to Your Career Dashboard")

    profile = st.session_state.profile
    jobs = st.session_state.jobs
    matched = st.session_state.matched_jobs

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "CV STATUS",
            "Analyzed" if profile else "Pending"
        )

    with c2:
        metric_card("JOBS FOUND", len(jobs))

    with c3:
        metric_card("MATCHED JOBS", len(matched))

    with c4:
        scores = [
            j["match_score"]
            for j in matched
            if j.get("match_score") is not None
        ]

        avg = round(sum(scores) / len(scores), 1) if scores else 0
        metric_card("AVERAGE MATCH", f"{avg}%")

    st.markdown("## Platform Modules")

    modules = [
        ("📄", "CV Analysis", "Understand your education, skills and experience."),
        ("🔍", "Job Finder", "Discover job opportunities from the internet."),
        ("🎯", "Job Matching", "Compare your skills with job requirements."),
        ("📊", "Skill Roadmap", "Identify skills you need to improve."),
        ("🧑‍💼", "Career Counseling", "Get AI-powered career recommendations.")
    ]

    cols = st.columns(2)

    for i, (emoji, title, description) in enumerate(modules):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"### {emoji} {title}")
                st.write(description)

    if profile:
        st.markdown("## Candidate Overview")
        st.write("**Name:**", profile.get("name", "Not available"))
        st.write("**Education:**", profile.get("education", "Not available"))

        st.markdown("### Your Skills")
        show_list(profile.get("skills", []))

    else:
        st.info("Upload your CV in the CV Analysis module to get started.")

    if st.session_state.matched_jobs:
        st.markdown("## Top Job Matches")

        top_jobs = st.session_state.matched_jobs[:3]

        for job in top_jobs:
            score = job.get("match_score")

            with st.container(border=True):
                st.markdown(f"### {job.get('title', 'Job')}")
                st.write(job.get("company", "Company not available"))

                if score is not None:
                    st.progress(max(0, min(1, score / 100)))
                    st.write(f"Skill match: **{score}%**")


# =================================================
# CV ANALYSIS
# =================================================

elif page == "CV Analysis":

    st.markdown("## 📄 AI Resume Analyzer")

    st.write(
        "Upload your DOCX resume. Our AI will analyze your profile "
        "and identify suitable career opportunities."
    )

    uploaded_file = st.file_uploader(
        "Upload DOCX Resume",
        type=["docx"]
    )

    if uploaded_file:

        st.success(f"Uploaded: {uploaded_file.name}")

        if st.button("🚀 Analyze My CV", type="primary"):

            temp_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".docx"
                ) as temp:
                    temp.write(uploaded_file.getvalue())
                    temp_path = temp.name

                with st.spinner("AI is analyzing your resume..."):

                    cv_text = extract_docx_text(temp_path)

                    if not cv_text.strip():
                        raise ValueError(
                            "No text found. Please check your DOCX file."
                        )

                    profile = analyze_cv(cv_text)

                    st.session_state.profile = profile
                    reset_after_cv()

                st.success("CV Analysis Completed Successfully!")

            except Exception as e:
                st.error(f"CV Analysis Error: {e}")

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    if st.session_state.profile:

        profile = st.session_state.profile

        st.divider()
        st.markdown("### 👤 Candidate Information")

        c1, c2 = st.columns(2)

        with c1:
            st.markdown("**Candidate Name**")
            st.subheader(profile.get("name", "Not available"))

        with c2:
            st.markdown("**Education**")
            st.write(profile.get("education", "Not available"))

        st.divider()

        st.markdown("### 💻 Technical Skills")

        skills = profile.get("skills", [])

        st.metric("Total Skills Identified", len(skills))

        skill_cols = st.columns(3)

        for i, skill in enumerate(skills):
            with skill_cols[i % 3]:
                st.markdown(f"🔹 {skill}")

        st.divider()

        st.markdown("### 💼 Experience")

        for exp in profile.get("experience", []):

            with st.expander(exp.get("role", "Experience")):
                st.write("**Company:**", exp.get("company", ""))
                st.write("**Duration:**", exp.get("duration", ""))
                st.write("**Description:**", exp.get("description", ""))

        st.markdown("### 🚀 Projects")

        for project in profile.get("projects", []):

            with st.expander(project.get("title", "Project")):
                st.write(project.get("description", ""))

        st.markdown("### 🎯 Suitable Job Roles")
        show_list(profile.get("suitable_job_roles", []))

        st.markdown("### 📌 Skills to Improve")
        show_list(profile.get("missing_skills", []))

        st.markdown("### 💡 Career Suggestions")
        show_list(profile.get("career_suggestions", []))


# =================================================
# JOB FINDER
# =================================================

elif page == "Job Finder":

    st.markdown("## 🔍 Live Job Finder")

    if not st.session_state.profile:

        st.warning("Please analyze your CV first.")

    else:

        st.write("Search opportunities based on your CV profile.")

        if st.button("🔎 Search Live Jobs", type="primary"):

            try:
                with st.spinner("Searching for job opportunities..."):

                    jobs = search_jobs(st.session_state.profile)

                    st.session_state.jobs = jobs
                    st.session_state.matched_jobs = []
                    st.session_state.roadmap = None
                    st.session_state.career = None

                st.success(f"{len(jobs)} job results retrieved.")

            except Exception as e:
                st.error(f"Job Search Error: {e}")

        jobs = st.session_state.jobs

        if jobs:

            st.divider()

            search_text = st.text_input(
                "Filter jobs by title or company"
            )

            filtered_jobs = [
                job for job in jobs
                if search_text.lower() in (
                    str(job.get("title", "")) +
                    str(job.get("company", ""))
                ).lower()
            ]

            st.write(f"Showing {len(filtered_jobs)} results")

            for i, job in enumerate(filtered_jobs, 1):

                with st.container(border=True):

                    st.markdown(
                        f"### {i}. {job.get('title', 'Job Result')}"
                    )

                    st.write(
                        f"🏢 **Company:** {job.get('company', 'Not available')}"
                    )

                    c1, c2 = st.columns(2)

                    with c1:
                        st.write(
                            f"📍 **Location:** {job.get('location', 'Not available')}"
                        )

                    with c2:
                        st.write(
                            f"💼 **Job Type:** {job.get('job_type', 'Not available')}"
                        )

                    st.write(
                        f"**Experience:** {job.get('experience', 'Not specified')}"
                    )

                    st.write(job.get("description", ""))

                    with st.expander("Required Skills"):
                        show_list(job.get("required_skills", []))

                    if safe_link(job.get("link", "")):
                        st.link_button(
                            "View Job Opportunity ↗",
                            job["link"]
                        )


# =================================================
# JOB MATCHING
# =================================================

elif page == "Job Matching":

    st.markdown("## 🎯 Intelligent Job Matching")

    if not st.session_state.jobs:
        st.warning("Please search for jobs first.")

    else:

        if st.button("⚡ Calculate Job Matches", type="primary"):

            try:
                with st.spinner("Comparing your CV with job requirements..."):

                    st.session_state.matched_jobs = match_jobs(
                        st.session_state.profile,
                        st.session_state.jobs
                    )

                    st.session_state.roadmap = None
                    st.session_state.career = None

                st.success("Job matching completed!")

            except Exception as e:
                st.error(f"Matching Error: {e}")

        matched = st.session_state.matched_jobs

        if matched:

            scores = [
                j.get("match_score")
                for j in matched
                if j.get("match_score") is not None
            ]

            avg = round(sum(scores) / len(scores), 1) if scores else 0

            c1, c2, c3 = st.columns(3)

            c1.metric("Jobs Evaluated", len(matched))
            c2.metric("Average Skill Match", f"{avg}%")
            c3.metric(
                "Best Match",
                f"{max(scores)}%" if scores else "N/A"
            )

            st.divider()

            for job in matched:

                score = job.get("match_score")

                with st.container(border=True):

                    st.markdown(f"### {job.get('title', 'Job')}")

                    st.write(
                        f"🏢 {job.get('company', 'Company not available')}"
                    )

                    if score is not None:

                        st.progress(max(0, min(1, score / 100)))

                        st.markdown(
                            f"**Skill Compatibility: {score}%**"
                        )

                    else:
                        st.warning(
                            "Not enough required skill information to calculate a match."
                        )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("**✅ Matched Skills**")
                        show_list(job.get("matched_skills", []))

                    with col2:
                        st.markdown("**📌 Missing Skills**")
                        show_list(job.get("missing_skills", []))

                    if safe_link(job.get("link", "")):
                        st.link_button("View Job ↗", job["link"])


            # Skill gap chart
            all_missing = []

            for job in matched:
                all_missing.extend(job.get("missing_skills", []))

            if all_missing:

                st.divider()
                st.markdown("### 📊 Most Common Skill Gaps")

                gap_counts = (
                    pd.Series(all_missing)
                    .value_counts()
                    .head(10)
                )

                st.bar_chart(gap_counts)


# =================================================
# SKILL ROADMAP
# =================================================

elif page == "Skill Roadmap":

    st.markdown("## 📚 Personalized Skill Roadmap")

    if not st.session_state.matched_jobs:

        st.warning("Complete Job Matching first.")

    else:

        st.write(
            "Your personalized learning plan is generated "
            "using your CV and matched job requirements."
        )

        if st.button("🚀 Generate My Roadmap", type="primary"):

            try:
                with st.spinner("Building your learning roadmap..."):

                    st.session_state.roadmap = generate_skill_roadmap(
                        st.session_state.profile,
                        st.session_state.matched_jobs
                    )

                st.success("Your roadmap is ready!")

            except Exception as e:
                st.error(f"Roadmap Error: {e}")

        roadmap = st.session_state.roadmap

        if roadmap:

            st.markdown("### 🎯 Priority Skills")

            show_list(roadmap.get("priority_skills", []))

            st.divider()

            plans = [
                ("30_days", "📅 First 30 Days", "Foundation"),
                ("60_days", "📅 Days 31–60", "Practice"),
                ("90_days", "📅 Days 61–90", "Projects")
            ]

            cols = st.columns(3)

            for i, (key, title, subtitle) in enumerate(plans):

                with cols[i]:

                    with st.container(border=True):
                        st.markdown(f"### {title}")
                        st.caption(subtitle)
                        show_list(roadmap.get(key, []))

            st.divider()

            st.markdown("### 🛠️ Recommended Projects")
            show_list(roadmap.get("project_ideas", []))

            st.markdown("### 🌐 Learning Resources")
            show_list(roadmap.get("learning_resources", []))


# =================================================
# CAREER COUNSELING
# =================================================

elif page == "Career Counseling":

    st.markdown("## 🧑‍💼 AI Career Counseling")

    if not st.session_state.profile:

        st.warning("Analyze your CV first.")

    else:

        st.write(
            "Get personalized career recommendations based "
            "on your education, skills and job opportunities."
        )

        if st.button("✨ Generate Career Advice", type="primary"):

            try:
                with st.spinner("AI career counselor is thinking..."):

                    st.session_state.career = career_counseling(
                        st.session_state.profile,
                        st.session_state.matched_jobs,
                        st.session_state.roadmap or {}
                    )

                st.success("Career counseling completed!")

            except Exception as e:
                st.error(f"Career Counseling Error: {e}")

        career = st.session_state.career

        if career:

            st.divider()

            st.markdown("### 🏆 Best Career Path")

            with st.container(border=True):
                st.subheader(
                    str(career.get("best_career_path", "Not available"))
                )

            sections = [
                ("recommended_roles", "🎯 Recommended Roles"),
                ("internship_suggestions", "💼 Internship Suggestions"),
                ("short_term_goals", "📅 Short-Term Goals"),
                ("long_term_goals", "🚀 Long-Term Goals"),
                ("interview_preparation", "🎤 Interview Preparation"),
                ("career_advice", "💡 Career Advice")
            ]

            for key, title in sections:

                st.markdown(f"### {title}")

                with st.container(border=True):
                    show_list(career.get(key, []))


# =================================================
# REPORT DOWNLOAD
# =================================================

st.sidebar.divider()

if st.session_state.profile:

    report_json = json.dumps(
        get_report(),
        indent=4,
        ensure_ascii=False,
        default=str
    )

    st.sidebar.download_button(
        "⬇️ Download Career Report",
        data=report_json,
        file_name="SmartJob_Career_Report.json",
        mime="application/json"
    )

st.sidebar.caption("SmartJob Advisor V2 | Groq AI")

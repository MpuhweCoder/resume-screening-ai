"""Streamlit interface for Resume Screening AI."""

from pathlib import Path
from time import strftime

import pandas as pd
import streamlit as st

from resume_screener.pipeline import screen_uploads
from resume_screener.report import candidate_summary

SAMPLE_JD = Path(__file__).parent / "data" / "job_descriptions" / "data_scientist.txt"

st.set_page_config(page_title="Resume Screening AI", page_icon="📄", layout="wide")
st.markdown(
    """
    <style>
    .stApp {
        background: #f4f6f8;
        color: #233447;
    }
    .block-container {
        max-width: 1180px;
        padding: 2rem 2rem 3.5rem;
    }
    .page-header {
        margin-bottom: 1.65rem;
        padding-bottom: 1.2rem;
        border-bottom: 1px solid #dfe5eb;
    }
    .page-header .eyebrow {
        margin: 0 0 0.35rem;
        color: #497d87;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.11em;
        text-transform: uppercase;
    }
    .page-header h1 {
        margin: 0;
        color: #17364f;
        font-size: clamp(1.8rem, 3vw, 2.35rem);
        font-weight: 680;
        letter-spacing: -0.035em;
    }
    .page-header .description {
        max-width: 700px;
        margin: 0.5rem 0 0;
        color: #647587;
        font-size: 1rem;
        line-height: 1.55;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #dfe5eb;
        border-radius: 12px;
        background: #fff;
        box-shadow: 0 3px 12px rgba(28, 48, 68, 0.035);
    }
    [data-testid="stTextArea"] textarea {
        border-color: #d5dee6;
        border-radius: 8px;
        background: #fcfdfe;
        line-height: 1.5;
    }
    [data-testid="stFileUploader"] {
        border-radius: 8px;
    }
    [data-testid="stMetric"] {
        padding: 0.8rem 1rem;
        border: 1px solid #dfe5eb;
        border-radius: 10px;
        background: #fff;
    }
    .stButton > button,
    [data-testid="stDownloadButton"] > button {
        width: 100%;
        min-height: 2.65rem;
        border-radius: 8px;
        font-weight: 600;
    }
    [data-testid="stDataFrame"] {
        border: 1px solid #dfe5eb;
        border-radius: 10px;
        overflow: hidden;
    }
    @media (max-width: 640px) {
        .block-container {
            padding: 1.25rem 0.85rem 2.5rem;
        }
        .page-header {
            margin-bottom: 1.2rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <header class="page-header">
        <p class="eyebrow">Candidate screening</p>
        <h1>Resume Screening AI</h1>
        <p class="description">
            Compare resumes with a job description, review the evidence behind each match,
            and export a ranked shortlist.
        </p>
    </header>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([1.15, 0.85], gap="large")
with left:
    with st.container(border=True):
        st.subheader("Job description")
        st.caption("Paste the role requirements. You can edit the example before screening.")
        job_description = st.text_area(
            "Job description text",
            value=SAMPLE_JD.read_text(encoding="utf-8") if SAMPLE_JD.exists() else "",
            height=330,
            label_visibility="collapsed",
            placeholder="Paste a job description here…",
        )
with right:
    with st.container(border=True):
        st.subheader("Resume files")
        st.caption("Upload one or more PDF or text resumes.")
        uploaded_files = st.file_uploader(
            "Choose resume files",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            help="Supported formats: PDF, TXT, and Markdown.",
        )
        if uploaded_files:
            st.markdown(f"**{len(uploaded_files)} file(s) selected**")
            for uploaded_file in uploaded_files:
                size = uploaded_file.size
                size_label = f"{size / 1024:.1f} KB" if size < 1024 * 1024 else f"{size / (1024 * 1024):.1f} MB"
                st.caption(f"{uploaded_file.name} · {size_label}")
        else:
            st.caption("No resumes selected.")

can_analyze = bool(job_description.strip() and uploaded_files)
if st.button(
    "Analyze and rank candidates",
    type="primary",
    disabled=not can_analyze,
):
    with st.spinner("Extracting resume text and calculating candidate matches…"):
        candidates, errors = screen_uploads(
            job_description,
            [(file.name, file.getvalue()) for file in uploaded_files],
        )
    st.session_state["screening_results"] = {
        "candidates": candidates,
        "errors": errors,
        "uploaded_count": len(uploaded_files),
        "analyzed_count": len(candidates),
        "screened_at": strftime("%Y-%m-%d %H:%M"),
    }

results = st.session_state.get("screening_results")
if results:
    st.markdown("---")
    st.subheader("Screening results")
    st.caption(f"Latest screening · {results['screened_at']}")

    for filename, message in results["errors"].items():
        st.warning(f"{filename}: {message}")

    candidates = results["candidates"]
    if candidates:
        average_similarity = sum(candidate.text_similarity for candidate in candidates) / len(candidates)
        metrics = st.columns(3)
        metrics[0].metric("Resumes uploaded", results["uploaded_count"])
        metrics[1].metric("Candidates analyzed", results["analyzed_count"])
        metrics[2].metric("Average text similarity", f"{average_similarity:.1%}")
        st.caption(
            "Candidates are ranked by a combined score: 40% text similarity and 60% "
            "required/preferred skill coverage. A stated experience requirement may apply "
            "a small score adjustment."
        )

        st.markdown("#### Candidate ranking")
        rows = []
        for candidate in candidates:
            rows.append(
                {
                    "Rank": candidate.rank,
                    "Candidate": candidate.name,
                    "Skills": ", ".join(candidate.skills) or "None detected",
                    "Education": "; ".join(candidate.education) or "Not detected",
                    "Experience": (
                        f"{candidate.years_experience:g} years"
                        if candidate.years_experience is not None
                        else "Not stated"
                    ),
                    "Match score": round(candidate.score * 100, 1),
                    "Text similarity": round(candidate.text_similarity * 100, 1),
                }
            )
        dataframe = pd.DataFrame(rows)
        st.dataframe(
            dataframe,
            hide_index=True,
            column_config={
                "Rank": st.column_config.NumberColumn("Rank", format="%d"),
                "Skills": st.column_config.TextColumn("Extracted skills", width="large"),
                "Match score": st.column_config.ProgressColumn(
                    "Match score",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%",
                ),
                "Text similarity": st.column_config.ProgressColumn(
                    "Text similarity",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%",
                ),
            },
        )
        st.download_button(
            "Download ranking as CSV",
            dataframe.to_csv(index=False),
            file_name="candidate-ranking.csv",
            mime="text/csv",
        )

        st.markdown("#### Candidate summaries")
        for candidate in candidates:
            with st.expander(f"#{candidate.rank} · {candidate.name} · {candidate.score * 100:.1f}% match"):
                st.code(candidate_summary(candidate), language="text")
    elif results["errors"]:
        st.info("No resumes could be analyzed. Review the file messages above and try again.")
    else:
        st.info("No candidates were returned for this screening.")

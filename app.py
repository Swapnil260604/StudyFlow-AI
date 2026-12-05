import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from utils.ai_engine import generate_study_workflow
from utils.pdf_parser import extract_text_from_file

project_env = Path(__file__).resolve().parent / ".env"
load_dotenv(project_env)

st.set_page_config(page_title="StudyFlow AI", page_icon="S", layout="wide")

st.title("StudyFlow AI")
st.caption("Turn lecture PDFs or syllabi into summaries, deadlines, flashcards, and a study schedule.")

with st.sidebar:
    st.header("Study Preferences")
    study_days = st.slider("Target Prep Window (Days)", 1, 14, 5)
    daily_hours = st.slider("Daily Study Time (Hours)", 0.5, 6.0, 2.0, 0.5)
    st.divider()
    st.info("Upload a lecture PDF, lab manual, exam syllabus, or paste raw study text.")

uploaded_file = st.file_uploader("Upload Lecture Notes or Syllabus", type=["pdf", "txt"])
raw_text_input = st.text_area("Or paste lecture notes or syllabus text", height=140)

configured_key = os.getenv("GEMINI_API_KEY", "").strip()
if not configured_key or configured_key == "your_google_ai_studio_api_key_here":
    st.warning("Add a valid Gemini API key to `.env` as `GEMINI_API_KEY=...`, then refresh this page.")

if st.button("Generate Study Workflow", type="primary", use_container_width=True):
    pdf_bytes = None
    if uploaded_file is not None:
        with st.spinner("Extracting text from file..."):
            source_text = extract_text_from_file(uploaded_file)
            if uploaded_file.name.lower().endswith(".pdf"):
                pdf_bytes = uploaded_file.getvalue()
    elif raw_text_input.strip():
        source_text = raw_text_input.strip()
    else:
        st.warning("Please upload a PDF/TXT file or paste text first.")
        st.stop()

    if not source_text.strip() and pdf_bytes is None:
        st.error("No readable text was found in the source.")
        st.stop()

    with st.spinner("Running AI workflow automation..."):
        try:
            workflow = generate_study_workflow(
                source_text,
                study_days,
                daily_hours,
                pdf_bytes=pdf_bytes,
            )
            st.session_state["workflow"] = workflow
            st.session_state["study_days"] = study_days
        except Exception as error:
            st.error(f"Workflow generation failed: {error}")

if "workflow" in st.session_state:
    workflow = st.session_state["workflow"]
    st.success(f"Workflow ready: **{workflow.title}**")

    col1, col2, col3 = st.columns(3)
    col1.metric("Key Concepts", len(workflow.key_concepts))
    col2.metric("Action Items", len(workflow.action_items))
    col3.metric("Flashcards", len(workflow.flashcards))

    summary_tab, tasks_tab, cards_tab, plan_tab = st.tabs(
        ["Summary", "Deadlines", "Flashcards", "Study Plan"]
    )

    with summary_tab:
        st.subheader("Executive Summary")
        st.write(workflow.executive_summary)
        st.subheader("Core Concepts")
        for concept in workflow.key_concepts:
            st.markdown(f"- **{concept}**")

    with tasks_tab:
        st.subheader("Extracted Action Items")
        if workflow.action_items:
            rows = "".join(
                f"<tr><td>{item.task}</td><td>{item.due_info}</td><td>{item.priority}</td></tr>"
                for item in workflow.action_items
            )
            st.markdown(
                "<table style='width:100%; border-collapse:collapse'>"
                "<thead><tr><th>Task</th><th>Due</th><th>Priority</th></tr></thead>"
                f"<tbody>{rows}</tbody></table>",
                unsafe_allow_html=True,
            )
        else:
            st.info("No explicit deadlines or action items were found.")

    with cards_tab:
        st.subheader("Interactive Flashcards")
        for index, card in enumerate(workflow.flashcards, start=1):
            with st.expander(f"Q{index} [{card.difficulty}] - {card.question}"):
                st.write(f"**Answer:** {card.answer}")

    with plan_tab:
        days = st.session_state.get("study_days", study_days)
        st.subheader(f"{days}-Day Study Schedule")
        if workflow.study_schedule:
            header = "Day,Focus Topic,Duration (Minutes),Activity\n"
            rows = "".join(
                f"<tr><td>{block.day}</td><td>{block.focus_topic}</td><td>{block.duration_minutes}</td><td>{block.activity}</td></tr>"
                for block in workflow.study_schedule
            )
            st.markdown(
                "<table style='width:100%; border-collapse:collapse'>"
                "<thead><tr><th>Day</th><th>Focus Topic</th><th>Duration</th><th>Activity</th></tr></thead>"
                f"<tbody>{rows}</tbody></table>",
                unsafe_allow_html=True,
            )
            csv_rows = "".join(
                ",".join([
                    f'"{block.day}"',
                    f'"{block.focus_topic}"',
                    str(block.duration_minutes),
                    f'"{block.activity}"',
                ]) + "\n"
                for block in workflow.study_schedule
            )
            st.download_button(
                "Download Study Schedule (CSV)",
                (header + csv_rows).encode("utf-8"),
                file_name="study_schedule.csv",
                mime="text/csv",
            )
        else:
            st.info("No study schedule was generated.")

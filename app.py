import tempfile
from pathlib import Path

import streamlit as st

from resume_parser import extract_job, final_score, parse_resume, read_resume


st.set_page_config(
    page_title="Resume Screening",
    page_icon=":material/description:",
    layout="wide",
)

st.title("Resume screening", anchor=False)
st.caption("Compare candidate resumes with the configured software engineering role.")

with st.sidebar:
    st.header("About", divider="gray")
    st.write("Creator: M Mohit Reddy")
    st.write("Model: `openai/gpt-oss-20b`")
    st.write("Formats: PDF and DOCX")

with st.container(border=True):
    uploaded_files = st.file_uploader(
        "Upload candidate resumes",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        help="Select one or more PDF or DOCX files.",
    )

if uploaded_files:
    st.caption(f"{len(uploaded_files)} resume(s) selected")

if st.button("Analyze resumes", type="primary", disabled=not uploaded_files):
    results = []
    progress = st.progress(0)
    status = st.empty()

    with st.spinner("Analyzing resumes..."):
        job = extract_job()

    for index, uploaded_file in enumerate(uploaded_files):
        status.write(f"Processing {uploaded_file.name}...")
        suffix = Path(uploaded_file.name).suffix.lower()
        temporary_path = Path(tempfile.gettempdir()) / f"resume_screening_{index}{suffix}"
        temporary_path.write_bytes(uploaded_file.getvalue())

        try:
            resume = parse_resume(read_resume(temporary_path))
            match = final_score(job, resume)
            results.append(
                {
                    "Candidate": resume.name or uploaded_file.name,
                    "Score": round(match.score, 1),
                    "Email": resume.email or "Not provided",
                    "Skills": ", ".join(resume.skills) or "Not identified",
                    "Details": match.details,
                }
            )
        except Exception as error:
            st.warning(f"Skipped {uploaded_file.name}: {error}")
        finally:
            temporary_path.unlink(missing_ok=True)

        progress.progress((index + 1) / len(uploaded_files))

    progress.empty()
    status.empty()
    st.session_state["results"] = sorted(results, key=lambda item: item["Score"], reverse=True)

results = st.session_state.get("results", [])
if results:
    st.subheader("Results", divider="gray")

    best = results[0]
    average = sum(item["Score"] for item in results) / len(results)
    with st.container(horizontal=True, gap="medium"):
        st.metric("Top candidate", best["Candidate"])
        st.metric("Highest score", f"{best['Score']:.1f}%")
        st.metric("Average score", f"{average:.1f}%")

    table_rows = [
        {"Rank": index + 1, "Candidate": item["Candidate"], "Score": f"{item['Score']:.1f}%", "Email": item["Email"]}
        for index, item in enumerate(results)
    ]
    st.dataframe(table_rows, width="stretch", hide_index=True)

    st.subheader("Details", divider="gray")
    for item in results:
        with st.expander(f"{item['Candidate']} · {item['Score']:.1f}%"):
            st.write(f"**Email:** {item['Email']}")
            st.write(f"**Skills:** {item['Skills']}")
            st.json(item["Details"])
else:
    st.info("Upload resumes above to begin screening.")

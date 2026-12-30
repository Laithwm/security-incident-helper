"""The screen for the security incident helper.

Start it with:  streamlit run app.py

Streamlit runs this whole file again after every click. Anything that has to
survive a click, such as the AI's answer, is kept in st.session_state.
"""

import csv
import html
import re
from contextlib import closing

import streamlit as st

import helper
from next_steps import steps_for

SAMPLES_FILE = "data/reports.csv"


def load_samples():
    """Return the sample reports, as {report text: report id}."""
    with open(SAMPLES_FILE, encoding="utf-8", newline="") as file:
        return {row["report"]: row["report_id"] for row in csv.DictReader(file)}


def highlight(report, evidence):
    """Return the report as HTML, with the AI's evidence marked."""
    safe_report = html.escape(report)  # so text in a report can't act as code on the page
    if not helper.is_in_report(evidence, report):
        return safe_report
    # Match the same words even if the spacing or capital letters are different.
    words = [re.escape(html.escape(word)) for word in evidence.strip(" .\"'").split()]
    return re.sub(r"\s+".join(words), r"<mark>\g<0></mark>", safe_report, count=1, flags=re.IGNORECASE)


def show_next_sample():
    """Put the next sample in the box and clear the old answer."""
    samples = list(load_samples())
    number = st.session_state.get("sample_number", 0)
    st.session_state.report_box = samples[number % len(samples)]
    st.session_state.sample_number = number + 1
    clear_answer()


def clear_answer():
    for name in ["suggestion", "report", "final_type", "summary"]:
        st.session_state.pop(name, None)


def build_note(report, incident_type, summary, missing):
    """Put everything into one text file to send or file away."""
    lines = ["SECURITY INCIDENT NOTE", "", f"Type: {incident_type}", "", "Summary", summary, "", "Next steps"]
    lines += [f"- {step}" for step in steps_for(incident_type)]
    lines += ["", "Still unknown"]
    lines += [f"- {detail}" for detail in missing] or ["- nothing on the checklist"]
    lines += ["", "Original report", report]
    return "\n".join(lines)


# ---------- 1. Put in a report ----------

st.set_page_config(page_title="Security incident helper", layout="wide")
st.title("Security incident helper")
st.write("Paste an incident report. The AI suggests what type it is and shows its evidence. You decide.")

st.text_area("Incident report", key="report_box", height=170, on_change=clear_answer)
left, right, _ = st.columns([1, 1, 3])
check_clicked = left.button("Check report", type="primary", width="stretch")
right.button("Use a sample", on_click=show_next_sample, width="stretch")

if check_clicked:
    clear_answer()
    report = st.session_state.report_box.strip()
    if not report:
        st.warning("Paste a report first, or use a sample.")
        st.stop()
    try:
        with st.spinner("Reading the report. The first one can take a minute."):
            st.session_state.suggestion = helper.ask_model(report)
            st.session_state.report = report
    except Exception as problem:
        st.error(f"The AI model didn't answer. Check that Ollama is running, then try again. ({problem})")
        st.stop()

if "suggestion" not in st.session_state:
    st.stop()  # nothing to show yet


# ---------- 2. Show the AI's suggestion ----------

report = st.session_state.report
suggestion = st.session_state.suggestion
final_type = st.session_state.get("final_type")  # empty until the person decides
missing = helper.find_missing(suggestion, report, final_type or suggestion.type)

st.divider()
report_side, answer_side = st.columns([3, 2], gap="large")

with report_side:
    st.subheader("The report")
    st.html(f"<div style='white-space: pre-wrap'>{highlight(report, suggestion.evidence)}</div>")
    if helper.is_in_report(suggestion.evidence, report):
        st.caption("The marked words are the AI's evidence.")
    else:
        st.warning(f"The AI's evidence is not word for word in the report, so check it yourself: {suggestion.evidence}")

with answer_side:
    st.subheader(f"AI suggests: {suggestion.type}")
    st.write(helper.TYPES[suggestion.type].capitalize() + ".")
    st.markdown("**Missing from the report**")
    st.markdown("\n".join(f"- {detail}" for detail in missing) or "Nothing on the checklist.")


# ---------- 3. The person decides ----------

    if final_type is None:
        type_names = list(helper.TYPES)
        choice = st.selectbox("Your decision", type_names, index=type_names.index(suggestion.type))
        if st.button("Approve" if choice == suggestion.type else "Save correction", type="primary"):
            with closing(helper.open_database()) as db:
                missing = helper.find_missing(suggestion, report, choice)
                report_id = load_samples().get(report, "pasted")
                helper.save_review(db, report_id, report, suggestion, missing, choice)
            st.session_state.final_type = choice
            st.rerun()
        st.stop()  # the next steps wait for the person's decision

    st.success(f"Saved as {final_type}.")


# ---------- 4. Next steps and summary ----------

st.divider()
steps_side, summary_side = st.columns([3, 2], gap="large")

with steps_side:
    st.subheader("What to do next")
    for step in steps_for(final_type):
        st.checkbox(step, key=f"{final_type}: {step}", wrap=True)

with summary_side:
    st.subheader("Draft for a manager")
    if "summary" not in st.session_state:
        try:
            with st.spinner("Writing a draft."):
                st.session_state.summary = helper.write_summary(report, missing)
        except Exception as problem:
            st.error(f"The AI couldn't write a summary. ({problem})")
            st.stop()
    summary = st.text_area("Read it and edit it before you send it.", key="summary", height=260)
    new_numbers = helper.find_new_numbers(summary, report)
    if new_numbers:
        st.warning("These numbers are not in the report, so check them: " + ", ".join(new_numbers))
    st.download_button("Download the note", build_note(report, final_type, summary, missing), "incident-note.txt")

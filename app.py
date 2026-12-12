"""One resume, one or many jobs. Each job is its own graph run that pauses for your review."""
import hmac
import io
import re
import uuid
import zipfile

import streamlit as st
from langgraph.types import Command

from src.agents.resume_parser import resume_parser
from src.graph import build_graph
from src.tools.pdf_reader import read_resume
from src.tools.scraper import fetch_job

st.set_page_config(page_title="Job Application Assistant")
st.title("Job Application Assistant")


def check_password():
    """Ask for a password only when APP_PASSWORD is set in Streamlit secrets."""
    try:
        password = st.secrets.get("APP_PASSWORD")
    except FileNotFoundError:  # running locally without a secrets file
        return
    if not password or st.session_state.get("unlocked"):
        return
    entered = st.text_input("Password", type="password")
    if entered and hmac.compare_digest(entered.encode(), str(password).encode()):
        st.session_state.unlocked = True
        st.rerun()
    if entered:
        st.error("Wrong password")
    st.stop()


check_password()


@st.cache_resource
def get_graph():
    return build_graph()


graph = get_graph()


def config_for(job):
    return {"configurable": {"thread_id": job["thread_id"]}}


def collect_jobs():
    jobs = []
    for number, slot in enumerate(st.session_state.slots, 1):
        url = st.session_state[f"url-{slot}"].strip()
        text = st.session_state[f"text-{slot}"].strip()
        if text:  # a pasted description wins over the link
            jobs.append({"label": f"Job {number}", "text": text})
        elif url:
            jobs.append({"label": f"Job {number}", "url": url})
    return jobs


def add_slot():
    st.session_state.slots.append(uuid.uuid4().hex[:6])


def remove_slot(slot):
    st.session_state.slots.remove(slot)


def run_job(job, resume_text, resume):
    job["thread_id"] = uuid.uuid4().hex[:8]
    job.pop("error", None)
    try:
        text = job.get("text") or fetch_job(job["url"])
        graph.invoke(
            {"resume_text": resume_text, "resume": resume, "job_text": text}, config_for(job)
        )
    except Exception as exc:  # one bad job must not stop the others
        job["error"] = str(exc)


if "batch" not in st.session_state:
    if "slots" not in st.session_state:
        st.session_state.slots = [uuid.uuid4().hex[:6]]
    pdf = st.file_uploader("Resume (PDF)", type="pdf")
    for number, slot in enumerate(st.session_state.slots, 1):
        with st.container(border=True):
            st.subheader(f"Job {number}")
            st.text_input("Job link", key=f"url-{slot}")
            st.text_area("...or paste the job description", height=150, key=f"text-{slot}")
            if len(st.session_state.slots) > 1:
                st.button("Remove", key=f"remove-{slot}", on_click=remove_slot, args=(slot,))
    st.button("+ Add another job", on_click=add_slot)
    if st.button("Start", type="primary"):
        jobs = collect_jobs()
        if not pdf or not jobs:
            st.error("Add a resume and at least one job.")
            st.stop()
        try:
            resume_text = read_resume(pdf)
            with st.spinner("Reading resume..."):
                resume = resume_parser({"resume_text": resume_text})["resume"]
        except Exception as exc:
            st.error(str(exc))
            st.stop()
        st.session_state.resume = (resume_text, resume)
        st.session_state.batch = jobs
        bar = st.progress(0.0)
        for i, job in enumerate(jobs, 1):
            bar.progress((i - 1) / len(jobs), f"Job {i} of {len(jobs)}: {job['label']}")
            run_job(job, resume_text, resume)
        st.rerun()
    st.stop()


rows, ready, failed = [], [], []
for job in st.session_state.batch:
    snapshot = graph.get_state(config_for(job))
    values = snapshot.values
    if job.get("error") or not values.get("critique"):
        failed.append(job)
        rows.append({"Job": job["label"], "Match %": None, "Critic": None, "Status": "Failed"})
        continue
    name = f"{values['job']['company']} - {values['job']['role']}"
    saved = bool(values.get("output_path"))
    rows.append({
        "Job": name,
        "Match %": values["gap_report"]["match_score"],
        "Critic": values["critique"]["score"],
        "Status": "Approved" if saved else "Needs review",
    })
    ready.append((values["gap_report"]["match_score"], name, job, values, saved))

ready.sort(key=lambda item: item[0], reverse=True)
st.subheader("Summary")
st.dataframe(sorted(rows, key=lambda r: r["Match %"] or -1, reverse=True), hide_index=True)

for job in failed:
    st.error(f"{job['label']}: {job.get('error', 'Run stopped early')}")
if failed and st.button("Retry failed jobs"):
    with st.spinner("Retrying..."):
        for job in failed:
            run_job(job, *st.session_state.resume)
    st.rerun()

st.subheader("Review")
for match, name, job, values, saved in ready:
    tid = job["thread_id"]
    with st.expander(f"{'Approved: ' if saved else ''}{name} ({match}% match)"):
        st.write("**Missing:**", ", ".join(values["gap_report"]["gaps"]) or "nothing")
        if values["critique"]["unsupported_claims"]:
            st.warning("Check these claims: " + "; ".join(values["critique"]["unsupported_claims"]))
        st.markdown("\n".join(f"- {b}" for b in values["draft"]["resume_bullets"]))
        if saved:
            st.text(values["draft"]["cover_letter"])
            continue
        round_no = len(values["score_history"])
        letter = st.text_area("Cover letter (editable)", values["draft"]["cover_letter"],
                              height=300, key=f"letter-{tid}-{round_no}")
        feedback = st.text_input("Changes you want", key=f"fb-{tid}-{round_no}")
        answer = None
        if st.button("Approve and save", key=f"ok-{tid}", type="primary"):
            answer = {"approved": True, "cover_letter": letter}
        if st.button("Rewrite", key=f"re-{tid}") and feedback:
            answer = {"approved": False, "feedback": feedback}
        if answer:
            try:
                with st.spinner("Working..."):
                    graph.invoke(Command(resume=answer), config_for(job))
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

approved = [(name, v) for _, name, _, v, saved in ready if saved]
if approved:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        for i, (name, v) in enumerate(approved, 1):
            folder = f"{i}_{re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_')}"
            z.writestr(f"{folder}/cover_letter.md", v["draft"]["cover_letter"])
            z.writestr(f"{folder}/resume_bullets.md",
                       "\n".join(f"- {b}" for b in v["draft"]["resume_bullets"]))
    st.download_button("Download approved (.zip)", buffer.getvalue(), "applications.zip")

if st.sidebar.button("Start over"):
    del st.session_state.batch
    st.rerun()
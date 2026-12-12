import json

from src import llm
from src.state import Draft, State

SYSTEM = (
    "Write 4-6 tailored resume bullets and a cover letter under 250 words. "
    "Format the letter as a greeting, 3 short paragraphs and a sign-off, "
    "separated by blank lines. Include one specific point about the company "
    "from company_research, if available. Avoid filler and buzzwords. "
    "Use only facts found in the resume. Never invent skills, numbers or employers. "
    "Do not claim any listed gap. Follow the human feedback and critic fixes."
)


def writer(state: State):
    user = json.dumps({
        "resume": state["resume"],
        "job": state["job"],
        "gap_report": state["gap_report"],
        "company_research": state.get("research", ""),
        "previous_draft": state.get("draft"),
        "critic_fixes": state.get("critique"),
        "human_feedback": state.get("human_feedback", []),
    })
    return {
        "draft": llm.structured(Draft, SYSTEM, user),
        "revision_count": state.get("revision_count", 0) + 1,
    }

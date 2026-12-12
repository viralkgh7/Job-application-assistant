import json

from src import config, llm
from src.state import Critique, State

SYSTEM = (
    "You are a strict recruiter. Score the draft from 1 to 10 for job fit, keyword "
    "coverage and clarity. List every claim the resume does not support; any such "
    "claim means the score is at most 5."
)


def critic(state: State):
    user = json.dumps({"resume": state["resume"], "job": state["job"], "draft": state["draft"]})
    critique = llm.structured(Critique, SYSTEM, user)
    return {"critique": critique, "score_history": [critique["score"]]}


def route_after_critic(state: State):
    c = state["critique"]
    good = c["score"] >= config.PASS_SCORE and not c["unsupported_claims"]
    if good or state["revision_count"] >= config.MAX_REVISIONS:
        return "human_review"
    return "writer"

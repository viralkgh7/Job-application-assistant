import json

from src import llm
from src.state import GapReport, State

SYSTEM = (
    "Compare the resume with the job. Count a requirement as a strength only if the "
    "resume gives evidence for it. Be strict."
)


def gap_analyzer(state: State):
    user = json.dumps({"resume": state["resume"], "job": state["job"]})
    return {"gap_report": llm.structured(GapReport, SYSTEM, user)}

from langgraph.types import interrupt

from src.state import State


def human_review(state: State):
    # The graph pauses here. Resume with Command(resume={...}).
    answer = interrupt({"draft": state["draft"], "critique": state["critique"]})
    if answer.get("approved"):
        draft = dict(state["draft"])
        if answer.get("cover_letter"):
            draft["cover_letter"] = answer["cover_letter"]
        return {"approved": True, "draft": draft}
    return {
        "approved": False,
        "human_feedback": [answer.get("feedback", "")],
        "revision_count": 0,
    }


def route_after_review(state: State):
    return "save" if state["approved"] else "writer"

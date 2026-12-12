from src import llm
from src.state import Resume, State

SYSTEM = "Extract the resume into the schema. Copy facts only; never add or embellish."


def resume_parser(state: State):
    if state.get("resume"):  # already parsed (many-jobs mode parses once)
        return {"resume": state["resume"]}
    return {"resume": llm.structured(Resume, SYSTEM, state["resume_text"])}
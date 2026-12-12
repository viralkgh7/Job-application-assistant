import json
from pathlib import Path

from langchain_core.runnables import RunnableConfig

from src import config as settings
from src.state import State


def save(state: State, config: RunnableConfig):
    out = Path(settings.OUTPUT_DIR) / config["configurable"]["thread_id"]
    out.mkdir(parents=True, exist_ok=True)
    draft = state["draft"]
    bullets = "\n".join(f"- {b}" for b in draft["resume_bullets"])
    (out / "resume_bullets.md").write_text(bullets, encoding="utf-8")
    (out / "cover_letter.md").write_text(draft["cover_letter"], encoding="utf-8")
    report = {k: state.get(k) for k in ("job", "gap_report", "score_history", "sources")}
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return {"output_path": str(out)}

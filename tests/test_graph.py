"""Tests the graph wiring with a fake LLM, so no API key is needed."""
import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from src import config, llm
from src.graph import build_graph

FAKE = {
    "Resume": dict(name="A", skills=["Python"], experience=[], projects=[], education=[]),
    "JobPost": dict(company="Unknown", role="Dev", required_skills=["Python"],
                    nice_to_have=[], responsibilities=[], keywords=[]),
    "GapReport": dict(match_score=70, strengths=["Python"], gaps=[]),
    "Draft": dict(resume_bullets=["Built X"], cover_letter="Dear team"),
}


@pytest.fixture
def run(monkeypatch, tmp_path):
    def start(scores):
        it = iter(scores)

        def fake(schema, system, user):
            if schema.__name__ == "Critique":
                return dict(score=next(it), fixes=[], unsupported_claims=[])
            return FAKE[schema.__name__]

        monkeypatch.setattr(llm, "structured", fake)
        monkeypatch.setattr(config, "OUTPUT_DIR", str(tmp_path))
        graph = build_graph(InMemorySaver())
        cfg = {"configurable": {"thread_id": "t"}}
        return graph, cfg, graph.invoke({"resume_text": "r", "job_text": "j"}, cfg)

    return start


def test_critic_loop_then_approve(run):
    graph, cfg, result = run([5, 9])
    assert "__interrupt__" in result
    assert result["score_history"] == [5, 9]
    final = graph.invoke(Command(resume={"approved": True}), cfg)
    assert final["output_path"].endswith("t")


def test_loop_is_capped(run):
    _, _, result = run([3, 3, 3])
    assert result["revision_count"] == config.MAX_REVISIONS


def test_human_feedback_triggers_rewrite(run):
    graph, cfg, _ = run([9, 9])
    again = graph.invoke(Command(resume={"approved": False, "feedback": "shorter"}), cfg)
    assert "__interrupt__" in again
    assert again["human_feedback"] == ["shorter"]
    assert again["score_history"] == [9, 9]

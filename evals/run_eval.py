"""python -m evals.run_eval resume.pdf   (runs every .txt in evals/jobs)"""
import csv
import sys
import uuid
from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from src.graph import build_graph
from src.tools.pdf_reader import read_resume


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    jobs = sorted(Path("evals/jobs").glob("*.txt"))
    if not jobs:
        sys.exit("Add job descriptions as .txt files in evals/jobs")

    resume_text = read_resume(sys.argv[1])
    graph = build_graph(InMemorySaver())
    rows = []
    for job in jobs:
        cfg = {"configurable": {"thread_id": f"eval-{uuid.uuid4().hex[:8]}"}}
        graph.invoke({"resume_text": resume_text, "job_text": job.read_text(encoding="utf-8")}, cfg)
        state = graph.invoke(Command(resume={"approved": True}), cfg)
        scores = state["score_history"]
        rows.append({
            "job": job.stem,
            "match": state["gap_report"]["match_score"],
            "first_score": scores[0],
            "final_score": scores[-1],
            "rounds": len(scores),
            "unsupported_claims": len(state["critique"]["unsupported_claims"]),
        })
        print(rows[-1])

    with open("evals/results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

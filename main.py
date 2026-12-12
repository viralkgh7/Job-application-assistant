"""Command line: python main.py resume.pdf job.txt   (job can also be a URL)"""
import sys
import uuid
from pathlib import Path

from langgraph.types import Command

from src.graph import build_graph
from src.tools.pdf_reader import read_resume
from src.tools.scraper import fetch_job


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    resume, job = sys.argv[1], sys.argv[2]
    job_text = fetch_job(job) if job.startswith("http") else Path(job).read_text(encoding="utf-8")

    graph = build_graph()
    cfg = {"configurable": {"thread_id": uuid.uuid4().hex[:8]}}
    result = graph.invoke({"resume_text": read_resume(resume), "job_text": job_text}, cfg)

    while "__interrupt__" in result:
        data = result["__interrupt__"][0].value
        print("\n".join(f"- {b}" for b in data["draft"]["resume_bullets"]))
        print("\n" + data["draft"]["cover_letter"])
        print(f"\nCritic score: {data['critique']['score']}/10")
        feedback = input("\nPress Enter to approve, or type changes: ").strip()
        answer = {"approved": True} if not feedback else {"approved": False, "feedback": feedback}
        result = graph.invoke(Command(resume=answer), cfg)

    print("Saved to", result["output_path"])


if __name__ == "__main__":
    main()

# Job Application Assistant

A LangGraph pipeline that tailors resume bullets and a cover letter to a job post.

## Features
- Parallel branches for resume parsing, job analysis and company research
- Tool-using research agent (Tavily)
- Writer/critic reflection loop with a hard revision cap
- Human-in-the-loop approval using `interrupt()`
- SQLite checkpointing

## Setup
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env

Add keys to `.env`: Gemini from Google AI Studio, Tavily from tavily.com
(without a Tavily key, company research is skipped).

## Run
    streamlit run app.py
    python main.py resume.pdf job.txt
    python -m pytest
    python -m evals.run_eval resume.pdf

## Limitations
- Many job sites block scraping; paste the description instead.
- The critic is an LLM, so its score is a guide and not a hiring measure.
- Review every claim before sending an application.

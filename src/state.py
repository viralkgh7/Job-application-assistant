import operator
from typing import Annotated, TypedDict

from pydantic import BaseModel, Field


class Resume(BaseModel):
    name: str = Field(description="Candidate name")
    skills: list[str]
    experience: list[str] = Field(description="One entry per role, with achievements")
    projects: list[str]
    education: list[str]


class JobPost(BaseModel):
    company: str
    role: str
    required_skills: list[str]
    nice_to_have: list[str]
    responsibilities: list[str]
    keywords: list[str] = Field(description="Terms an ATS is likely to screen for")


class GapReport(BaseModel):
    match_score: int = Field(ge=0, le=100)
    strengths: list[str] = Field(description="Requirements the resume proves")
    gaps: list[str] = Field(description="Requirements the resume does not prove")


class Draft(BaseModel):
    resume_bullets: list[str]
    cover_letter: str


class Critique(BaseModel):
    score: int = Field(ge=1, le=10)
    fixes: list[str] = Field(description="Specific changes the writer should make")
    unsupported_claims: list[str] = Field(
        description="Claims in the draft that the resume does not support"
    )


class State(TypedDict, total=False):
    # inputs
    resume_text: str
    job_text: str
    # agent outputs
    resume: dict
    job: dict
    gap_report: dict
    research: str
    sources: list[str]
    draft: dict
    critique: dict
    # control
    revision_count: int
    score_history: Annotated[list[int], operator.add]
    human_feedback: Annotated[list[str], operator.add]
    approved: bool
    output_path: str

from pydantic import BaseModel, Field
from typing import List, Optional

class RecommendRequest(BaseModel):
    resume_text: str = Field(..., description="The raw text of the candidate's resume")

class CandidateInfo(BaseModel):
    name: str = Field(default="Unknown", description="Name of the candidate")
    skills: List[str] = Field(default_factory=list, description="List of skills extracted")
    experience_years: float = Field(default=0.0, description="Years of experience")
    preferred_roles: List[str] = Field(default_factory=list, description="Preferred job roles")
    education: str = Field(default="", description="Highest education level or details")

class RankedJob(BaseModel):
    id: int
    title: str
    company: str
    similarity_score: float
    explanation: str = ""

class RecommendResponse(BaseModel):
    candidate: CandidateInfo
    ranked_jobs: List[RankedJob]
    clarifying_question: str

class RefineRequest(BaseModel):
    resume_text: str
    clarifying_question: str
    candidate_answer: str

class RefineResponse(BaseModel):
    ranked_jobs: List[RankedJob]
    reasoning: str

class JobData(BaseModel):
    id: int
    title: str
    company: str
    location: str
    remote: bool
    skills: List[str]
    experience_years: float
    salary_lpa: float
    domain: str
    description: str

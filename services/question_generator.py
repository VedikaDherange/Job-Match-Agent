import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from typing import List, Dict, Any
from models.schemas import CandidateInfo, RankedJob
from utils.logger import get_logger
from services.ranking_service import ranking_service

load_dotenv(override=True)
logger = get_logger(__name__)

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

async def generate_smart_question(candidate: CandidateInfo, matched_jobs: List[RankedJob]) -> str:
    """
    Generates a single, dynamic clarifying question based on the candidate's profile and top matched jobs.
    """
    if not client.api_key:
        return "Are you willing to relocate or looking for strictly remote roles?"

    jobs_context = "\n".join([f"- {j.title} at {j.company}" for j in matched_jobs])
    
    prompt = f"""
You are an expert technical recruiter. Based on the candidate's profile and the top job matches, generate ONE smart, concise follow-up question.

Candidate Profile:
Name: {candidate.name}
Skills: {', '.join(candidate.skills)}
Experience: {candidate.experience_years} years
Preferred Roles: {', '.join(candidate.preferred_roles)}

Top Matched Jobs:
{jobs_context}

Task:
Identify an ambiguity, a missing crucial skill, or a preference uncertainty (e.g., remote vs onsite, specific industry) that would help filter or rerank these jobs better. 
Do NOT ask generic questions like "Tell me about yourself". Ask a targeted question.
Return ONLY the question string, nothing else.
"""

    try:
        response = await client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Error generating smart question: {e}")
        return "Could you clarify your preference for remote versus on-site work?"

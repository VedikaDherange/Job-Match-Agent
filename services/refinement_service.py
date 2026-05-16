from typing import Tuple, List
import json
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from models.schemas import RankedJob
from services.ranking_service import ranking_service
from services.embedding_service import get_embedding
from utils.logger import get_logger

load_dotenv(override=True)
logger = get_logger(__name__)
client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

async def refine_recommendations(resume_text: str, clarifying_question: str, candidate_answer: str) -> Tuple[List[RankedJob], str]:
    """
    Reranks the jobs based on the candidate's answer and generates reasoning for the new ranking.
    """
    # 1. Combine the resume text with the new QA context for a new embedding
    enriched_text = f"Resume:\n{resume_text}\n\nQ: {clarifying_question}\nA: {candidate_answer}"
    
    # 2. Get new embedding and rank
    try:
        new_ranked_jobs = await ranking_service.rank_jobs(enriched_text, top_k=5)
    except Exception as e:
        logger.error(f"Error ranking in refinement: {e}")
        new_ranked_jobs = []

    # 3. Generate reasoning for the new ranking using LLM
    reasoning = "Ranking updated based on your response."
    
    if client.api_key and new_ranked_jobs:
        jobs_summary = ", ".join([j.title for j in new_ranked_jobs])
        prompt = f"""
The candidate originally submitted a resume.
We asked: "{clarifying_question}"
They answered: "{candidate_answer}"

Based on their answer, we updated the top 5 job matches to: {jobs_summary}.
Explain in 2-3 sentences why the ranking changed or how their answer influenced these new recommendations.
"""
        try:
            response = await client.chat.completions.create(
                model="gemini-2.5-flash",
                messages=[
                    {"role": "system", "content": "You are a helpful career advisor."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150
            )
            reasoning = response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating refinement reasoning: {e}")
            
    return new_ranked_jobs, reasoning

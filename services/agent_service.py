import os
import json
from typing import List, Dict
from dotenv import load_dotenv
from openai import AsyncOpenAI
from models.schemas import CandidateInfo, RankedJob
from services.ranking_service import ranking_service
from utils.logger import get_logger

load_dotenv(override=True)
logger = get_logger(__name__)
client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

async def generate_match_reasoning(candidate: CandidateInfo, matched_jobs: List[RankedJob]) -> List[RankedJob]:
    """
    Uses OpenAI tools to generate personalized reasoning for why the candidate matches each job.
    """
    if not client.api_key:
        logger.warning("OpenAI client not initialized. Cannot generate reasoning.")
        return matched_jobs

    jobs_context = []
    for job in matched_jobs:
        job_data = ranking_service.jobs.get(job.id)
        if job_data:
            jobs_context.append({
                "job_id": job.id,
                "title": job.title,
                "company": job.company,
                "skills_required": job_data.skills,
                "domain": job_data.domain
            })

    candidate_dict = candidate.model_dump()
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "generate_match_reasoning",
                "description": "Generates natural language explanations for why a candidate matches a list of jobs.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "explanations": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "job_id": {
                                        "type": "integer",
                                        "description": "The ID of the job"
                                    },
                                    "explanation": {
                                        "type": "string",
                                        "description": "A 2-3 sentence explanation of why the candidate is a good fit, identifying strengths and missing skills."
                                    }
                                },
                                "required": ["job_id", "explanation"]
                            }
                        }
                    },
                    "required": ["explanations"]
                }
            }
        }
    ]

    try:
        response = await client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": "You are an expert technical recruiter AI. Evaluate the candidate against the matched jobs and explain the fit using the provided tool."},
                {"role": "user", "content": f"Candidate Profile:\n{json.dumps(candidate_dict)}\n\nMatched Jobs:\n{json.dumps(jobs_context)}"}
            ],
            tools=tools,
            tool_choice={"type": "function", "function": {"name": "generate_match_reasoning"}},
            max_tokens=500
        )

        tool_calls = response.choices[0].message.tool_calls
        if tool_calls:
            arguments = tool_calls[0].function.arguments
            parsed_data = json.loads(arguments)
            explanations_list = parsed_data.get("explanations", [])
            
            # Create a lookup dictionary
            exp_dict = {item["job_id"]: item["explanation"] for item in explanations_list}
            
            # Update the original matched jobs with a robust lookup (checking both int and str keys)
            for job in matched_jobs:
                job_explanation = exp_dict.get(job.id) or exp_dict.get(str(job.id))
                if job_explanation:
                    job.explanation = job_explanation
        
        return matched_jobs

    except Exception as e:
        logger.error(f"Failed to generate reasoning: {e}")
        return matched_jobs

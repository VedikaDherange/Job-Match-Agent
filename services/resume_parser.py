import json
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from models.schemas import CandidateInfo
from utils.logger import get_logger

load_dotenv(override=True)
logger = get_logger(__name__)

# Re-initialize client for safety, or use a dependency injected one
client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

async def parse_resume(resume_text: str) -> CandidateInfo:
    """
    Uses OpenAI's native tool calling to parse raw resume text into structured CandidateInfo.
    """
    if not client.api_key:
        logger.error("OpenAI client not initialized.")
        return CandidateInfo()

    tools = [
        {
            "type": "function",
            "function": {
                "name": "parse_resume",
                "description": "Extracts structured candidate information from raw resume text.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "The candidate's full name. If not found, use 'Unknown'."
                        },
                        "skills": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "A list of technical and soft skills extracted from the resume."
                        },
                        "experience_years": {
                            "type": "number",
                            "description": "Total estimated years of professional experience. If not explicitly stated, infer from dates. If impossible to infer, return 0."
                        },
                        "preferred_roles": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Roles the candidate is explicitly looking for or has predominantly worked in."
                        },
                        "education": {
                            "type": "string",
                            "description": "The candidate's highest education degree and institution."
                        }
                    },
                    "required": ["name", "skills", "experience_years", "preferred_roles", "education"]
                }
            }
        }
    ]

    try:
        response = await client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": "You are an expert technical recruiter system. Extract structured data from the following resume. Use the tool `parse_resume` to output the data."},
                {"role": "user", "content": f"Resume Text:\n{resume_text}"}
            ],
            tools=tools,
            tool_choice={"type": "function", "function": {"name": "parse_resume"}}
        )

        tool_calls = response.choices[0].message.tool_calls
        if tool_calls:
            arguments = tool_calls[0].function.arguments
            parsed_data = json.loads(arguments)
            return CandidateInfo(**parsed_data)
        else:
            logger.warning("No tool calls returned by the model.")
            return CandidateInfo()
            
    except Exception as e:
        logger.error(f"Failed to parse resume via LLM: {e}")
        # Return empty but valid CandidateInfo on failure
        return CandidateInfo()

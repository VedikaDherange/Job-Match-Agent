import json
import os
from typing import List, Dict, Any
from models.schemas import JobData
from utils.logger import get_logger

logger = get_logger(__name__)

def load_jobs_from_file(filepath: str = "data/jobs.json") -> List[JobData]:
    if not os.path.exists(filepath):
        logger.error(f"Job dataset not found at {filepath}")
        return []
        
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
            
        jobs = [JobData(**job) for job in raw_data]
        logger.info(f"Successfully loaded {len(jobs)} jobs from {filepath}")
        return jobs
    except Exception as e:
        logger.error(f"Failed to load jobs: {e}")
        return []

def get_job_text_for_embedding(job: JobData) -> str:
    """
    Combines job fields into a single string for semantic embedding.
    """
    skills_str = ", ".join(job.skills)
    text = (
        f"Title: {job.title}\n"
        f"Domain: {job.domain}\n"
        f"Skills Required: {skills_str}\n"
        f"Experience Required: {job.experience_years} years\n"
        f"Description: {job.description}"
    )
    return text

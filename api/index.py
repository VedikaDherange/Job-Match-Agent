import os
import sys

# Add the parent directory to sys.path so we can import from models, services, and utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Dict, Any

from models.schemas import RecommendRequest, RecommendResponse, RefineRequest, RefineResponse
from utils.load_jobs import load_jobs_from_file
from services.ranking_service import ranking_service
from services.resume_parser import parse_resume
from services.agent_service import generate_match_reasoning
from services.question_generator import generate_smart_question
from services.refinement_service import refine_recommendations
from utils.logger import get_logger

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load jobs and precompute embeddings
    logger.info("Application starting up. Loading dataset and computing embeddings...")
    
    # Ensure path is absolute for Vercel
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    jobs_path = os.path.join(root_dir, "data", "jobs.json")
    
    jobs = load_jobs_from_file(jobs_path)
    if jobs:
        await ranking_service.precompute_embeddings(jobs)
    else:
        logger.warning("No jobs loaded. The API will not function correctly.")
    yield
    # Shutdown
    logger.info("Application shutting down.")

app = FastAPI(
    title="Smart Job Match Agent API",
    description="Agentic backend for matching resumes to job descriptions.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "ok", "embeddings_ready": ranking_service.is_ready}

@app.post("/recommend", response_model=RecommendResponse)
async def recommend_jobs(request: RecommendRequest):
    if not ranking_service.is_ready:
        raise HTTPException(status_code=503, detail="Service is still initializing embeddings. Please try again in a few seconds.")
        
    if not request.resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text cannot be empty.")

    try:
        # Step 1: Parse the resume using LLM Tool Calling
        logger.info("Parsing resume...")
        candidate_info = await parse_resume(request.resume_text)

        # Step 2: Generate embedding and rank jobs
        logger.info("Ranking jobs...")
        ranked_jobs = await ranking_service.rank_jobs(request.resume_text, top_k=5)

        # Step 3: Generate matching reasoning for the top jobs
        logger.info("Generating match reasoning...")
        ranked_jobs_with_reasoning = await generate_match_reasoning(candidate_info, ranked_jobs)

        # Step 4: Generate a clarifying question
        logger.info("Generating clarifying question...")
        question = await generate_smart_question(candidate_info, ranked_jobs_with_reasoning)

        return RecommendResponse(
            candidate=candidate_info,
            ranked_jobs=ranked_jobs_with_reasoning,
            clarifying_question=question
        )

    except Exception as e:
        logger.error(f"Error in recommend endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/refine", response_model=RefineResponse)
async def refine_jobs(request: RefineRequest):
    if not ranking_service.is_ready:
        raise HTTPException(status_code=503, detail="Service is still initializing embeddings.")

    try:
        logger.info("Refining recommendations based on candidate feedback...")
        new_ranked_jobs, reasoning = await refine_recommendations(
            resume_text=request.resume_text,
            clarifying_question=request.clarifying_question,
            candidate_answer=request.candidate_answer
        )

        return RefineResponse(
            ranked_jobs=new_ranked_jobs,
            reasoning=reasoning
        )
    except Exception as e:
        logger.error(f"Error in refine endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

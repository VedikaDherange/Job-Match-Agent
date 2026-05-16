# Smart Job Match Agent

An intelligent backend API that matches resumes to jobs using semantic embeddings and a dynamic LLM-powered reasoning agent.

## Architecture Overview

The system is built with **FastAPI** for high performance and async capabilities. It uses **Google Gemini 2.5 Flash** and **gemini-embedding-001** via the OpenAI-compatible endpoint, ensuring high-quality vector matching and agentic reasoning on a generous free tier without the heavy memory footprint of local models (making it Vercel free-tier friendly).

The core agentic workflow involves:
1. **Resume Parser Tool**: Uses native tool calling to extract structured data (skills, experience) from unstructured text.
2. **Semantic Ranking**: Cosine similarity against precomputed job embeddings.
3. **Match Reasoning Tool**: Analyzes the top matched jobs against the candidate profile to generate personalized, non-generic explanations.
4. **Clarifying Question Generator**: Dynamically crafts one smart question based on missing gaps in the candidate's profile relative to the matched jobs.
5. **Refinement Loop**: Reranks and generates new reasoning based on the candidate's answer to the clarifying question.
6. **React + Tailwind Frontend**: A beautifully designed, interactive frontend that consumes the FastAPI endpoints to render parsed skills, job matches, and the dynamic refinement loop in real-time.

## Setup Instructions

**Maximum 5 commands to get started locally:**

```bash
# 1. Create and activate a virtual environment
python -m venv venv && source venv/bin/activate  # On Windows use `venv\Scripts\activate`

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env

# 4. Add your GEMINI_API_KEY to the .env file

# 5. Run the server
uvicorn api.index:app --reload

# 6. Run the frontend (in a new terminal)
cd frontend
npm install
npm run dev
```

## API Usage

### 1. `/recommend` (POST)
Ingests a raw resume and returns structured data, ranked jobs, reasoning, and a clarifying question.

```bash
curl -X POST http://localhost:8000/recommend \
-H "Content-Type: application/json" \
-d '{"resume_text": "Experienced backend engineer with 3 years of Python, FastAPI, and Docker experience. Looking for a fast-paced environment."}'
```

### 2. `/refine` (POST)
Takes the user's answer to the clarifying question and reranks the results.

```bash
curl -X POST http://localhost:8000/refine \
-H "Content-Type: application/json" \
-d '{
  "resume_text": "Experienced backend engineer...",
  "clarifying_question": "Are you open to fully remote roles or prefer hybrid?",
  "candidate_answer": "I prefer fully remote roles."
}'
```

## Deployment Guide

### Docker
The application includes a highly optimized, production-ready `Dockerfile`.

```bash
docker-compose up --build -d
```

### Vercel
The project is completely optimized for Vercel Serverless Functions.

1. Install Vercel CLI: `npm i -g vercel`
2. Run `vercel` in the project root.
3. Add your `GEMINI_API_KEY` in the Vercel dashboard environment variables.
4. The included `vercel.json` maps `api/index.py` appropriately for serverless execution.

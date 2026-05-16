import os
import httpx
from typing import List, Union
from dotenv import load_dotenv
from utils.logger import get_logger

load_dotenv(override=True)
logger = get_logger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

async def get_embedding(text: str, model: str = "models/gemini-embedding-001") -> List[float]:
    """
    Generates a single embedding for the given text using official Gemini API.
    """
    if not GEMINI_API_KEY:
        logger.error("GEMINI_API_KEY not initialized.")
        return []
    
    url = f"https://generativelanguage.googleapis.com/v1beta/{model}:embedContent?key={GEMINI_API_KEY}"
    payload = {
        "model": model,
        "content": {"parts": [{"text": text.replace("\n", " ")}]}
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["embedding"]["values"]
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        return []

async def get_embeddings_batch(texts: List[str], model: str = "models/gemini-embedding-001") -> List[List[float]]:
    """
    Generates embeddings for a batch of texts using official Gemini API.
    """
    if not GEMINI_API_KEY or not texts:
        return []
        
    url = f"https://generativelanguage.googleapis.com/v1beta/{model}:batchEmbedContents?key={GEMINI_API_KEY}"
    requests = []
    for t in texts:
        requests.append({
            "model": model,
            "content": {"parts": [{"text": t.replace("\n", " ")}]}
        })
    
    payload = {"requests": requests}
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return [emb["values"] for emb in data.get("embeddings", [])]
    except Exception as e:
        logger.error(f"Error generating batch embeddings: {e}")
        return []

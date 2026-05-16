from typing import List, Dict
from models.schemas import JobData, RankedJob
from services.embedding_service import get_embeddings_batch, get_embedding
from utils.similarity import rank_items
from utils.load_jobs import get_job_text_for_embedding
from utils.logger import get_logger

logger = get_logger(__name__)

class RankingService:
    def __init__(self):
        self.jobs: Dict[int, JobData] = {}
        self.job_embeddings: Dict[int, List[float]] = {}
        self.is_ready = False

    async def precompute_embeddings(self, jobs: List[JobData]):
        """
        Precomputes and caches embeddings for all jobs.
        To be called at startup.
        """
        if not jobs:
            logger.warning("No jobs provided for precomputation.")
            return

        self.jobs = {job.id: job for job in jobs}
        
        texts = [get_job_text_for_embedding(job) for job in jobs]
        logger.info(f"Computing embeddings for {len(texts)} jobs...")
        
        # Batch compute embeddings
        embeddings = await get_embeddings_batch(texts)
        if embeddings and len(embeddings) == len(jobs):
            for job, emb in zip(jobs, embeddings):
                self.job_embeddings[job.id] = emb
            self.is_ready = True
            logger.info("Job embeddings precomputed and cached successfully.")
        else:
            logger.error("Failed to compute embeddings for all jobs.")

    async def rank_jobs(self, resume_text: str, top_k: int = 5) -> List[RankedJob]:
        """
        Generates an embedding for the resume and ranks the precomputed jobs.
        """
        if not self.is_ready:
            raise Exception("RankingService is not ready. Embeddings not precomputed.")
            
        resume_embedding = await get_embedding(resume_text)
        if not resume_embedding:
            raise Exception("Failed to generate embedding for the resume.")
            
        ranked_tuples = rank_items(resume_embedding, self.job_embeddings)
        
        top_results = []
        for job_id, score in ranked_tuples[:top_k]:
            job = self.jobs[job_id]
            top_results.append(RankedJob(
                id=job.id,
                title=job.title,
                company=job.company,
                similarity_score=round(score, 4),
                explanation="" # To be filled by the agent
            ))
            
        return top_results

# Global instance
ranking_service = RankingService()

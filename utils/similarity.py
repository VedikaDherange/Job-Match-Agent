import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

def compute_similarity(embedding1: list[float], embedding2: list[float]) -> float:
    """
    Computes cosine similarity between two embeddings.
    Returns a float between -1.0 and 1.0.
    """
    if not embedding1 or not embedding2:
        return 0.0
    
    vec1 = np.array(embedding1).reshape(1, -1)
    vec2 = np.array(embedding2).reshape(1, -1)
    
    score = cosine_similarity(vec1, vec2)[0][0]
    return float(score)

def rank_items(query_embedding: list[float], item_embeddings: dict[int, list[float]]) -> list[tuple[int, float]]:
    """
    Ranks a dictionary of item embeddings against a query embedding.
    Returns a sorted list of tuples (item_id, similarity_score) descending.
    """
    if not query_embedding or not item_embeddings:
        return []
    
    item_ids = list(item_embeddings.keys())
    embeddings_matrix = np.array(list(item_embeddings.values()))
    
    query_vec = np.array(query_embedding).reshape(1, -1)
    
    # Compute all similarities at once
    similarities = cosine_similarity(query_vec, embeddings_matrix)[0]
    
    ranked = [(item_ids[i], float(similarities[i])) for i in range(len(item_ids))]
    ranked.sort(key=lambda x: x[1], reverse=True)
    
    return ranked

import numpy as np
from sentence_transformers import SentenceTransformer

_model = None

def get_embedder(model_name="all-MiniLM-L6-v2"):
    """Get or initialize the embedding model (singleton pattern)"""
    global _model
    if _model is None:
        _model = SentenceTransformer(model_name)
    return _model

def embed_texts(texts):
    """
    Generate embeddings for a list of texts using list comprehension.
    
    Args:
        texts: List of text strings
    
    Returns:
        List of embedding vectors (as lists)
    """
    model = get_embedder()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    
    # Convert to list of lists using list comprehension
    return [vec.astype(np.float32).tolist() for vec in embeddings]


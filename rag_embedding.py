import numpy as np
from sentence_transformers import SentenceTransformer
import streamlit as st

@st.cache_resource
def get_embedder(model_name="all-MiniLM-L6-v2"):
    """Get or initialize the embedding model (singleton pattern with Streamlit caching)"""
    return SentenceTransformer(model_name)

def embed_texts(texts):
    """
    Generate embeddings for a list of texts using list comprehension.
    """
    model = get_embedder()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    
    # Convert to list of lists using list comprehension
    return [vec.astype(np.float32).tolist() for vec in embeddings]
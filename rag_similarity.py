from rag_embedding import embed_texts

def retrieve_relevant_chunks(query_embeddings, collection, top_k=3):
    """
    Retrieve relevant chunks from vector database using semantic search.
    
    Args:
        query_embeddings: List of query embedding vectors
        collection: ChromaDB collection
        top_k: Number of top results to return
    
    Returns:
        Dictionary with 'documents', 'metadatas', and 'distances'
    """
    if not query_embeddings:
        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
    
    # Use the first query embedding
    query_embedding = query_embeddings[0] if isinstance(query_embeddings, list) else query_embeddings
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )
    
    return results


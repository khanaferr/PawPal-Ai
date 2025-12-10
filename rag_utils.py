# rag_utils.py
"""
Compatibility wrapper for rag_utils - redirects to new modular structure.
This file maintains backward compatibility while using the new modular RAG system.
"""
from rag_loading import load_documents_from_folder
from rag_chunking import chunk_text, chunk_documents
from rag_embedding import embed_texts, get_embedder
from rag_vector_db import get_db_collection, get_vector_db_client
from rag_similarity import retrieve_relevant_chunks
import uuid

# Compatibility functions
def load_documents(folder_path):
    """Compatibility wrapper for load_documents_from_folder"""
    return load_documents_from_folder(folder_path)

def get_chroma_collection(collection_name="vet_knowledge_base"):
    """Compatibility wrapper for get_db_collection"""
    return get_db_collection(collection_name)

def index_documents(folder_path, collection_name="vet_knowledge_base"):
    """
    Full Pipeline: Load -> Chunk -> Embed -> Store
    Compatibility function that uses the new modular structure.
    """
    # Load documents
    docs = load_documents_from_folder(folder_path)
    if not docs:
        return 0
    
    # Chunk documents
    chunks = chunk_documents(docs)
    
    # Generate embeddings
    text_list = [c["text"] for c in chunks]
    embeddings = embed_texts(text_list)
    
    # Get collection
    collection = get_db_collection(collection_name)
    
    # Prepare data using list comprehensions
    ids_list = [f"{uuid.uuid4()}" for _ in range(len(chunks))]
    metadata_list = [
        {
            "source": c.get("source", "unknown"),
            "doc_id": c.get("doc_id", 0),
            "chunk_id": c.get("chunk_id", 0)
        }
        for c in chunks
    ]
    
    # Upsert to vector DB
    collection.upsert(
        ids=ids_list,
        embeddings=embeddings,
        documents=text_list,
        metadatas=metadata_list
    )
    
    return len(chunks)

def retrieve_context(query, top_k=3, collection_name="vet_knowledge_base"):
    """
    Retrieve context from vector database.
    Compatibility wrapper for retrieve_relevant_chunks.
    """
    collection = get_db_collection(collection_name)
    query_embeddings = embed_texts([query])
    results = retrieve_relevant_chunks(query_embeddings, collection, top_k=top_k)
    
    if not results.get("documents"):
        return []
    
    # Return flattened list of documents
    return results["documents"][0] if results["documents"] else []

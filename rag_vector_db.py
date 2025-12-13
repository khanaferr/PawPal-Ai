import chromadb
import os
import streamlit as st

@st.cache_resource
def get_vector_db_client(persist_directory="./chroma_persist"):
    """
    Get or create ChromaDB client (singleton pattern with caching).
    """
    try:
        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        client = chromadb.PersistentClient(path=persist_directory)
        return client
    except Exception as e:
        error_msg = str(e)
        if "proxies" in error_msg.lower():
            raise Exception(
                f"ChromaDB initialization error (proxies issue). "
                f"Please install compatible httpx version: pip install httpx==0.27.2. "
                f"Original error: {error_msg}"
            )
        else:
            raise Exception(f"Failed to initialize ChromaDB client: {error_msg}")

def get_db_collection(my_db_collection_name="vet_knowledge_base"):
    """
    Get or create a ChromaDB collection.
    """
    client = get_vector_db_client()
    
    # Check if it exists
    existing_collections = [c.name for c in client.list_collections()]

    if my_db_collection_name in existing_collections:
        collection = client.get_collection(name=my_db_collection_name)
    else:
        collection = client.create_collection(name=my_db_collection_name)
    
    return collection
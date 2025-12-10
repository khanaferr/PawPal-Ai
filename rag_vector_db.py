import chromadb
import os

_vector_db_client = None
_collections_cache = {}

def get_vector_db_client(persist_directory="./chroma_persist"):
    """
    Get or create ChromaDB client (singleton pattern).
    
    Args:
        persist_directory: Directory to persist the database
    
    Returns:
        ChromaDB PersistentClient
    """
    global _vector_db_client

    if _vector_db_client is None:
        try:
            # Create directory if it doesn't exist
            os.makedirs(persist_directory, exist_ok=True)
            
            # Initialize ChromaDB client - use simple initialization to avoid proxy issues
            # This works with httpx 0.27.2 which is compatible with ChromaDB
            _vector_db_client = chromadb.PersistentClient(path=persist_directory)
        except Exception as e:
            # If there's still an error, provide helpful message
            error_msg = str(e)
            if "proxies" in error_msg.lower():
                raise Exception(
                    f"ChromaDB initialization error (proxies issue). "
                    f"Please install compatible httpx version: pip install httpx==0.27.2. "
                    f"Original error: {error_msg}"
                )
            else:
                raise Exception(f"Failed to initialize ChromaDB client: {error_msg}")

    return _vector_db_client

def get_db_collection(my_db_collection_name="vet_knowledge_base"):
    """
    Get or create a ChromaDB collection.
    Uses caching to avoid recreating collections.
    
    Args:
        my_db_collection_name: Name of the collection
    
    Returns:
        ChromaDB Collection object
    """
    global _collections_cache
    
    # Check cache first
    if my_db_collection_name in _collections_cache:
        return _collections_cache[my_db_collection_name]
    
    client = get_vector_db_client()
    existing_collections = [c.name for c in client.list_collections()]

    # Check if it exists
    if my_db_collection_name in existing_collections:
        collection = client.get_collection(name=my_db_collection_name)
    else:
        collection = client.create_collection(name=my_db_collection_name)

    # Cache the collection
    _collections_cache[my_db_collection_name] = collection
    
    return collection


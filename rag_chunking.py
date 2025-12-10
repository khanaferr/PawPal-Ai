# rag_chunking.py

def chunk_text(text, chunk_size=500, overlap=50):
    """
    Split text into overlapping chunks.
    
    Args:
        text: The text to chunk
        chunk_size: Size of each chunk in characters
        overlap: Number of overlapping characters between chunks
    
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        # Get chunk
        end = start + chunk_size
        chunk = text[start:end]
        
        chunks.append(chunk.strip())
        start = end - overlap  # Create overlap
    
    return chunks

def chunk_documents(documents, chunk_size=500, overlap=50):
    """
    Chunk multiple documents and add metadata using list comprehensions.
    
    Args:
        documents: List of document dictionaries with 'content' and 'source'
        chunk_size: Size of each chunk
        overlap: Overlap between chunks
    
    Returns:
        List of chunk dictionaries with metadata
    """
    print("\n" + "=" * 25)
    print("STEP 2: Chunking Documents")
    print("=" * 25)
    print(f"Chunk size: {chunk_size} characters")
    print(f"Overlap: {overlap} characters")
    print()
    
    all_chunks = []
    
    for doc_idx, doc in enumerate(documents):
        # Chunk the document
        chunks = chunk_text(doc['content'], chunk_size, overlap)
        
        # Use list comprehension to create chunk dictionaries with metadata
        doc_chunks = [
            {
                'text': chunk,
                'source': doc['source'],
                'doc_id': doc_idx,
                'chunk_id': chunk_idx,
                'chunk_length': len(chunk)
            }
            for chunk_idx, chunk in enumerate(chunks)
        ]
        
        all_chunks.extend(doc_chunks)
        
        print(f"Document {doc_idx + 1}: {doc['source']}")
        print(f"  - Created {len(chunks)} chunks")
    
    print(f"\nTotal chunks created: {len(all_chunks)}")
    
    return all_chunks


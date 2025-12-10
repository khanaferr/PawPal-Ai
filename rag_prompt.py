
def prepare_prompt(question, context_chunks):
    """
    Prepare RAG prompt with context and question.
    Uses list comprehension to format context chunks.
    
    Args:
        question: User's question
        context_chunks: List of relevant context chunks
    
    Returns:
        Formatted prompt string
    """
    if not context_chunks:
        return f"""You are a helpful veterinary assistant. Answer the following question.
If you don't have enough information, say so.

Question: {question}

Answer:"""
    
    # Use list comprehension to format context chunks
    formatted_context = "\n\n".join([
        f"Context {i+1}:\n{chunk}"
        for i, chunk in enumerate(context_chunks)
    ])
    
    prompt = f"""You are a helpful veterinary assistant. Use the following context to answer the user's question.
If the answer cannot be found in the context, say "I cannot find this information in the provided documents."

Context:
{formatted_context}

Question: {question}

Answer:"""
    
    return prompt


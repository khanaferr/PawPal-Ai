"""
Multi-Agent Workflow System implementing multiple agent patterns:
1. Router Pattern - Routes queries to specialized agents
2. Sequential/Orchestrator Pattern - Coordinates multiple agents in sequence
3. Parallel Pattern - Runs multiple agents simultaneously when needed
"""
import json
import re
from openai import OpenAI
from pawpal_db import search_pets_tool, get_statistics, PET_DB
from rag_embedding import embed_texts
from rag_vector_db import get_db_collection
from rag_similarity import retrieve_relevant_chunks
from rag_prompt import prepare_prompt
from rag_call_llm import generate_answer

def clean_json_response(response_content):
    """
    Helper to extract JSON from LLM response, handling Markdown code blocks.
    """
    try:
        # If content is wrapped in code blocks, extract it
        if "```" in response_content:
            # Look for json block specifically or just generic code block
            pattern = r"```(?:json)?\s*(.*?)\s*```"
            match = re.search(pattern, response_content, re.DOTALL)
            if match:
                response_content = match.group(1)
        return response_content.strip()
    except Exception:
        return response_content

def router_agent(user_query, client, model="deepseek-chat"):
    """
    Router Agent Pattern: Classifies queries and routes to appropriate specialist.
    """
    query_lower = user_query.lower()
    
    # Keyword based fallback (Fast path)
    adoption_keywords = ["adopt", "adoption", "pet for", "pets for", "looking for", "want a", "find a", "search for", "available", "breed", "breeds"]
    medical_keywords = ["symptom", "sick", "ill", "disease", "health", "medical", "vet", "veterinary", "treatment", "medicine", "poison", "toxic", "injury", "pain"]
    stats_keywords = ["statistic", "stats", "count", "total", "how many", "database", "summary", "overview"]
    
    adoption_score = sum(1 for keyword in adoption_keywords if keyword in query_lower)
    medical_score = sum(1 for keyword in medical_keywords if keyword in query_lower)
    stats_score = sum(1 for keyword in stats_keywords if keyword in query_lower)
    
    # Heuristic check first to save API calls
    if adoption_score > 0 and adoption_score >= medical_score and adoption_score >= stats_score:
        return "adoption_agent", 0.9
    
    if stats_score > 0 and stats_score >= medical_score:
        return "stats_agent", 0.9
    
    router_prompt = f"""
    Classify this query: "{user_query}"
    Categories: 
    1. ADOPTION (wanting a pet, searching for breeds, adoption questions)
    2. MEDICAL (symptoms, health, toxicity, care guides, veterinary advice)
    3. STATISTICS (database stats, pet counts, general info)
    
    Return JSON: {{"category": "ADOPTION" or "MEDICAL" or "STATISTICS", "confidence": 0.0-1.0}}
    """
    
    try:
        router_res = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": router_prompt}],
            response_format={"type": "json_object"},
            temperature=0.1
        )
        
        # Clean and parse JSON
        content = clean_json_response(router_res.choices[0].message.content)
        result = json.loads(content)
        
        routing_map = {
            "ADOPTION": "adoption_agent",
            "MEDICAL": "vet_agent",
            "STATISTICS": "stats_agent"
        }
        
        return routing_map.get(result.get("category", "MEDICAL"), "vet_agent"), result.get("confidence", 0.5)
    except Exception as e:
        print(f"Router error: {e}")
        # Fallback logic if LLM fails
        if adoption_score > 0:
            return "adoption_agent", 0.6
        if stats_score > 0:
            return "stats_agent", 0.6
        return "vet_agent", 0.5

def adoption_agent(user_query, client, model="deepseek-chat"):
    """
    Adoption Agent: Extracts parameters and uses tool to search pet database.
    """
    extract_prompt = f"""
    Extract pet preferences from: "{user_query}"
    Return JSON with keys: "species" (Dog/Cat/null), "energy" (High/Medium/Low/null), 
    "size" (Small/Medium/Large/null), "max_age" (number or null).
    """
    
    try:
        tool_res = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": extract_prompt}],
            response_format={"type": "json_object"},
            temperature=0.2
        )
        
        # Clean and parse JSON
        content = clean_json_response(tool_res.choices[0].message.content)
        params = json.loads(content)
        
        clean_params = {
            k: v for k, v in params.items() 
            if v is not None and v != "null" and v != ""
        }
        
        matches = search_pets_tool(
            species=clean_params.get('species'),
            energy=clean_params.get('energy'),
            size=clean_params.get('size'),
            max_age=clean_params.get('max_age')
        )
        
        if not matches:
            stats = get_statistics()
            return f"**PawPal Matchmaker:** No matches found for your criteria. We have {stats['total_pets']} pets available. Try adjusting your search!"
        
        formatted_matches = []
        for p in matches:
            fee = p.get("adoption_fee", 0) or 0
            fee_text = f"${fee}" if fee > 0 else "Free"
            formatted_matches.append(
                f"- **{p['name']}** ({p['breed']}, {p['age']} years, {p['energy']} energy) — {fee_text}"
            )
        
        return f"**PawPal Matchmaker:** Found {len(matches)} matches!\n\n" + "\n".join(formatted_matches)
    except Exception as e:
        return f"Error in adoption agent: {str(e)}"

def vet_agent(user_query, client, api_key, api_provider=None):
    """
    Vet Agent: Uses RAG to retrieve context and generate medical advice.
    """
    try:
        collection = get_db_collection("vet_knowledge_base")
        if not collection:
            return "**Dr. PawPal (Vet):** Error accessing knowledge base."

        query_embeddings = embed_texts([user_query])
        results = retrieve_relevant_chunks(query_embeddings, collection, top_k=4)
        
        context_chunks = results.get("documents", [[]])[0] if results.get("documents") else []
        
        if not context_chunks:
            return "**Dr. PawPal (Vet):** I don't have relevant information in my knowledge base. Please upload veterinary documents first, or consult a real veterinarian for urgent matters."
        
        prompt = prepare_prompt(user_query, context_chunks)
        answer = generate_answer(prompt, api_key, model=None, api_provider=api_provider)
        
        return f"**Dr. PawPal (Vet):** {answer}"
    except Exception as e:
        return f"**Dr. PawPal (Vet):** Error retrieving information: {str(e)}"

def stats_agent(user_query, client):
    """
    Statistics Agent: Provides database statistics.
    """
    try:
        stats = get_statistics()
        
        # Safe newline handling for f-strings
        nl = "\n"
        stats_text = f"""
**PawPal Statistics:**
- Total Pets Available: {stats['total_pets']}
- Average Age: {stats['average_age']:.1f} years
- Average Adoption Fee: ${stats['average_fee']:.2f}

**By Species:**
{nl.join([f"  - {species}: {count}" for species, count in stats['by_species'].items()])}

**By Energy Level:**
{nl.join([f"  - {energy}: {count}" for energy, count in stats['by_energy'].items()])}
"""
        return stats_text
    except Exception as e:
        return f"Error getting statistics: {str(e)}"

def sequential_orchestrator(user_query, client, api_key, model="deepseek-chat", api_provider=None):
    """
    Sequential Orchestrator Pattern: Coordinates multiple agents in sequence.
    """
    agent_type, confidence = router_agent(user_query, client, model)
    
    if agent_type == "adoption_agent":
        response = adoption_agent(user_query, client, model)
    elif agent_type == "vet_agent":
        response = vet_agent(user_query, client, api_key, api_provider=api_provider)
    elif agent_type == "stats_agent":
        response = stats_agent(user_query, client)
    else:
        response = vet_agent(user_query, client, api_key, api_provider=api_provider)
    
    if confidence < 0.6:
        enrichment = f"\n\n*Note: I'm {confidence*100:.0f}% confident this is the right answer. If this doesn't help, please rephrase your question.*"
        response += enrichment
    
    return response

def run_agent_system(user_query, api_key, api_provider=None):
    """
    Main entry point for the multi-agent system.
    """
    if not api_key:
        return "Error: API key is required."
    
    try:
        api_key = api_key.strip() if api_key else None
        
        base_url = None
        # Detect provider logic
        if api_provider and api_provider.lower() == "deepseek":
            is_deepseek = True
        elif api_provider and api_provider.lower() == "openai":
            is_deepseek = False
        else:
            is_deepseek = "deepseek" in api_key.lower() or len(api_key) > 60
        
        if is_deepseek:
            base_url = "https://api.deepseek.com/v1"
            model = "deepseek-chat"
        else:
            model = "gpt-4o-mini"
        
        client = OpenAI(api_key=api_key, base_url=base_url)
        response = sequential_orchestrator(user_query, client, api_key, model, api_provider)
        
        return response
    except Exception as e:
        error_str = str(e)
        if "invalid_api_key" in error_str.lower() or "401" in error_str or "authentication" in error_str.lower():
            return f"System error: API authentication failed. Please verify your API key is correct and active. Error: {error_str}"
        return f"System error: {error_str}"
from openai import OpenAI

def generate_answer(prompt, api_key, model=None, api_provider=None):
    """
    Generate answer using LLM API (OpenAI/DeepSeek compatible).
    Automatically detects DeepSeek API key and uses appropriate model.
    
    Args:
        prompt: The prompt to send to the LLM
        api_key: API key for the LLM service
        model: Model name to use (auto-detected if None)
        api_provider: Optional provider name ("deepseek" or "openai") to avoid detection issues
    
    Returns:
        Generated answer string
    """
    if not api_key:
        return "Error: API key is required."
    
    try:
        api_key = api_key.strip() if api_key else None
        
        if not api_key:
            return "Error: API key is required."
        
        base_url = None
        if api_provider and api_provider.lower() == "deepseek":
            is_deepseek = True
        elif api_provider and api_provider.lower() == "openai":
            is_deepseek = False
        else:
            if "deepseek" in api_key.lower():
                is_deepseek = True
            elif len(api_key) > 60:
                is_deepseek = True
            elif api_key.startswith("sk-") and 45 <= len(api_key) <= 60:
                is_deepseek = False
            else:
                is_deepseek = False
        
        if is_deepseek:
            base_url = "https://api.deepseek.com/v1"
            if model is None:
                model = "deepseek-chat"
        else:
            if model is None:
                model = "gpt-4o-mini"
        
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful veterinary assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
    except Exception as e:
        error_str = str(e)
        error_type = type(e).__name__
        
        provider_used = "DeepSeek" if is_deepseek else "OpenAI"
        endpoint_used = base_url if base_url else "OpenAI default"
        
        if any(keyword in error_str.lower() for keyword in ["invalid_api_key", "401", "incorrect api key", "authentication", "unauthorized"]):
            full_error = f"{error_type}: {error_str}"
            return f"Error generating answer: API authentication failed.\n\nProvider attempted: {provider_used}\nEndpoint: {endpoint_used}\nModel: {model}\n\nError details: {full_error}\n\nPossible issues:\n1. API key is incorrect or expired\n2. Wrong provider selected (tried {provider_used} but key might be for the other provider)\n3. API key doesn't have required permissions\n4. Account billing/quota issues\n\nPlease verify:\n- Your API key in .env file matches the provider ({provider_used})\n- The key is active and has credits/quota\n- You're using the correct environment variable name\n\nGet new API keys at:\n- OpenAI: https://platform.openai.com/account/api-keys\n- DeepSeek: https://platform.deepseek.com/api_keys"
        
        if any(keyword in error_str.lower() for keyword in ["402", "insufficient", "balance", "quota", "credit", "payment"]):
            return f"Error generating answer: Insufficient API balance/quota.\n\nProvider: {provider_used}\nError: {error_str}\n\nYour {provider_used} account has insufficient balance or quota. Please:\n1. Add credits to your {provider_used} account\n2. Check your usage limits\n3. Consider switching to the other provider temporarily\n\nAccount management:\n- DeepSeek: https://platform.deepseek.com/user/balance\n- OpenAI: https://platform.openai.com/account/billing"
        
        return f"Error generating answer ({provider_used}): {error_type}: {error_str}"


import requests
import logging
import json
from django.conf import settings

logger = logging.getLogger(__name__)

class OpenRouterService:
    """
    Unified AI Reasoning Service via OpenRouter.
    Provides access to GPT-4, Claude 3, Gemini, and Llama 3 models.
    """
    
    @staticmethod
    def chat_completion(messages, model=None, temperature=0.7, max_tokens=1000):
        """
        Sends a chat completion request to OpenRouter.
        """
        target_model = model or settings.DEFAULT_MODEL
        if target_model and '/' not in target_model:
            target_model = "google/gemini-2.0-flash-001"
        url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "HTTP-Referer": "https://agentos.financial", # Required by OpenRouter
            "X-Title": "AgentOS",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": target_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            if not getattr(settings, 'OPENROUTER_API_KEY', None) or 'placeholder' in settings.OPENROUTER_API_KEY:
                logger.error("OPENROUTER_API_KEY is missing or invalid.")
                return None
                
            response = requests.post(url, headers=headers, data=json.dumps(payload))
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"OpenRouter Error ({response.status_code}): {response.text}")
                return None
        except Exception as e:
            logger.error(f"OpenRouter Connection Failed: {str(e)}")
            return None

    @staticmethod
    def extract_structured_data(text, schema_description):
        """
        Uses a powerful model to extract structured data from raw text.
        """
        messages = [
            {"role": "system", "content": f"Extract structured data as JSON according to this schema: {schema_description}"},
            {"role": "user", "content": text}
        ]
        # Use the centrally configured free model for extraction
        return OpenRouterService.chat_completion(messages, model=settings.EXTRACTION_MODEL)

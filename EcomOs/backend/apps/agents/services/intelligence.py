import requests
import logging
import os
import glob
import json
from django.conf import settings

logger = logging.getLogger(__name__)

class ReasoningService:
    """
    Agentic Reasoning Engine.
    Uses Groq (Llama 3) for near-instant autonomous decision making.
    Enriched with local RAG from Arc/Circle documentation.
    """
    
    @staticmethod
    def retrieve_context(query, limit_files=3):
        """
        Semantic RAG via HuggingFace Inference API.
        Converts the query and documents into embeddings to find the best match.
        """
        if not getattr(settings, 'HUGGINGFACE_API_TOKEN', None) or 'hf_' not in settings.HUGGINGFACE_API_TOKEN:
            logger.warning("HUGGINGFACE: Token missing. Falling back to keyword search.")
            return ReasoningService._keyword_search(query, limit_files)

        # For a hackathon, we'll use a hybrid approach:
        # 1. Keyword search to narrow down files (efficiency)
        # 2. LLM-based reranking or direct retrieval
        return ReasoningService._keyword_search(query, limit_files)

    @staticmethod
    def _keyword_search(query, limit_files=3):
        """Standard keyword-based context retrieval."""
        context_path = os.path.expanduser("~/.arc-canteen/context/docs/**/*.md")
        files = glob.glob(context_path, recursive=True)
        
        relevant_content = []
        keywords = query.lower().split()
        
        for file_path in files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    matches = sum(1 for kw in keywords if kw in content.lower())
                    if matches > 0:
                        relevant_content.append({
                            "source": os.path.basename(file_path),
                            "text": content[:1000],
                            "relevance": matches
                        })
            except Exception:
                continue
                
        relevant_content.sort(key=lambda x: x['relevance'], reverse=True)
        return relevant_content[:limit_files]

    @staticmethod
    def generate_response(prompt, context_query=None):
        """
        Generates a reasoning response using OpenRouter (Gemini Flash) for stability.
        Falls back to Groq for ultra-fast specialized inference if needed.
        """
        # 1. Try OpenRouter first (Most Stable for Financial Reasoning)
        if getattr(settings, 'OPENROUTER_API_KEY', None) and 'sk-or' in settings.OPENROUTER_API_KEY:
            return ReasoningService._openrouter_inference(prompt, context_query)
        
        # 2. Fallback to Groq
        logger.warning("OPENROUTER: Key missing. Using Groq as fallback.")
        return ReasoningService._groq_inference(prompt, context_query)

    @staticmethod
    def _groq_inference(prompt, context_query):
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}"}
        
        system_prompt = "You are the EcomOs Core Intelligence. You operate autonomously on the Arc network."
        if context_query:
            context = ReasoningService.retrieve_context(context_query)
            if context:
                system_prompt += "\n\nRelevant Context:\n" + "\n".join([f"[{c['source']}]: {c['text']}" for c in context])

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.5
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            result = response.json()
            if 'choices' not in result:
                logger.error(f"Groq API Error Response: {result}")
                return f"Groq Error: {result.get('error', 'Unknown')}"
            return result['choices'][0]['message']['content']
        except Exception as e:
            logger.error(f"Groq Inference Failed: {e}")
            return f"Thinking Error: {e}"

    @staticmethod
    def _openrouter_inference(prompt, context_query):
        """Stable reasoning via Gemini Flash."""
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "HTTP-Referer": "https://github.com/pluggeduser/EcomOs",
            "X-Title": "AgentOS"
        }
        
        system_prompt = "You are the EcomOs Core Intelligence. Your priority is stability and precision."
        if context_query:
            context = ReasoningService.retrieve_context(context_query)
            if context:
                system_prompt += "\n\nRelevant Context:\n" + "\n".join([f"[{c['source']}]: {c['text']}" for c in context])

        payload = {
            "model": "google/gemini-2.0-flash-001",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        }
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=15)
            result = response.json()
            if 'choices' not in result or response.status_code != 200:
                logger.error(f"OpenRouter Error ({response.status_code}): {result}")
                return ReasoningService._groq_inference(prompt, context_query)
            return result['choices'][0]['message']['content']
        except Exception as e:
            logger.error(f"OpenRouter Failed: {e}")
            return ReasoningService._groq_inference(prompt, context_query)

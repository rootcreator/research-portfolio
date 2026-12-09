import requests
import logging
import json
import xml.etree.ElementTree as ET
from django.conf import settings

logger = logging.getLogger(__name__)

class NewsIntelligenceService:
    """
    Agentic Social Intelligence.
    Replaces Twitter API with RSS Ingestion + Groq Sentiment Analysis.
    """

    @staticmethod
    def fetch_latest_narratives(query="crypto"):
        """Fetches the latest news headlines via Google News RSS."""
        url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
        
        try:
            response = requests.get(url, timeout=10)
            root = ET.fromstring(response.content)
            headlines = []
            for item in root.findall('.//item')[:10]:
                headlines.append({
                    "title": item.find('title').text,
                    "link": item.find('link').text,
                    "pubDate": item.find('pubDate').text
                })
            return headlines
        except Exception as e:
            logger.error(f"RSS Fetch Failed: {e}")
            return []

    @staticmethod
    def analyze_narrative(headlines):
        """Uses Groq to analyze the overall market narrative from headlines."""
        if not headlines:
            return "NEUTRAL", 0.5, "No data available."

        if not getattr(settings, 'GROQ_API_KEY', None) or 'your_groq_key' in settings.GROQ_API_KEY:
            return "NEUTRAL", 0.5, "API Key Missing."

        context = "\n".join([f"- {h['title']}" for h in headlines])
        prompt = f"""
        Analyze the overall market sentiment and narrative based on these headlines:
        {context}
        
        Respond ONLY with a JSON object: {{\"sentiment\": \"BULLISH/BEARISH/NEUTRAL\", \"confidence\": 0.0-1.0, \"narrative_summary\": \"string\"}}
        """

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(url, json=payload, headers=headers)
            result = response.json()
            if 'choices' not in result:
                logger.error(f"Groq Social API Error Response: {result}")
                return "NEUTRAL", 0.5, f"Groq Error: {result.get('error', 'Unknown')}"
            analysis = json.loads(result['choices'][0]['message']['content'])
            return analysis.get('sentiment'), analysis.get('confidence'), analysis.get('narrative_summary')
        except Exception as e:
            logger.error(f"Groq Narrative Analysis Failed: {e}")
            return "NEUTRAL", 0.5, "Analysis failed."

class RedditService:
    """Reddit monitoring via RapidAPI."""
    @staticmethod
    def get_subreddit_info(subreddit):
        if not getattr(settings, 'RAPIDAPI_KEY', None) or 'placeholder' in settings.RAPIDAPI_KEY or 'your_' in settings.RAPIDAPI_KEY:
            raise ValueError("RAPIDAPI_KEY is missing or invalid.")
            
        url = "https://reddit3.p.rapidapi.com/v1/reddit/subreddit/info"
        querystring = {"subreddit": subreddit}
        headers = {
            "x-rapidapi-key": settings.RAPIDAPI_KEY,
            "x-rapidapi-host": "reddit3.p.rapidapi.com",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, params=querystring, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Reddit RapidAPI Failed: {e}")
            raise

class TwitterService:
    """Twitter (X) search via RapidAPI."""
    @staticmethod
    def search_tweets(query, max_results=5):
        if not getattr(settings, 'RAPIDAPI_KEY', None) or 'placeholder' in settings.RAPIDAPI_KEY or 'your_' in settings.RAPIDAPI_KEY:
            raise ValueError("RAPIDAPI_KEY is missing or invalid.")
            
        url = "https://twitter-api45.p.rapidapi.com/search.php"
        querystring = {"query": query, "search_type": "Top"}
        headers = {
            "x-rapidapi-key": settings.RAPIDAPI_KEY,
            "x-rapidapi-host": "twitter-api45.p.rapidapi.com",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, params=querystring, timeout=10)
            response.raise_for_status()
            data = response.json()
            # extract tweets
            tweets = data.get('timeline', []) or data.get('tweets', [])
            results = []
            for t in tweets[:max_results]:
                text = t.get('text') or t.get('full_text') or ""
                results.append({"text": text, "user": t.get('user', {}).get('screen_name', 'unknown')})
            return results
        except Exception as e:
            logger.error(f"Twitter RapidAPI Failed: {e}")
            raise

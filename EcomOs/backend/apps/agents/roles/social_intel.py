from .base import BaseAgentService
from apps.agents.services.social import TwitterService, RedditService, NewsIntelligenceService
from apps.agents.services.intelligence import ReasoningService
import json

class SocialIntelligenceAgent(BaseAgentService):
    """
    Agent specialized in Narrative Detection and Sentiment Analysis.
    Synthesizes Twitter (RapidAPI), Reddit (RapidAPI), and News signals.
    """
    
    def run(self, task):
        workflow = task.workflow
        query = task.input_payload.get('query', 'USDC')
        
        # Normalize and map query to supported system assets/protocols
        normalized = str(query).strip().upper()
        mapping = {
            'USDC': 'USDC',
            'EURC': 'EURC',
            'ARC NETWORK': 'Arc Network',
            'ARC': 'Arc Network',
            'ETHEREUM': 'Ethereum',
            'ETH': 'Ethereum',
            'POLYGON': 'Polygon',
            'MATIC': 'Polygon',
            'AAVE': 'Aave',
            'POLYMARKET': 'Polymarket',
            'UNISWAP': 'Uniswap',
            'SWAP': 'Uniswap'
        }
        
        if normalized in mapping:
            query = mapping[normalized]
        else:
            query = 'USDC'
            
        self.log(workflow, f"Initiating Narrative Detection for: {query}")
        
        # 1. Gather Social Sentiment
        tweets = []
        reddit_info = {}
        try:
            tweets = TwitterService.search_tweets(query, max_results=5)
        except Exception as e:
            self.log(workflow, f"Twitter search failed: {e}", level="WARNING")
            
        try:
            # query info for CryptoCurrency or the search query
            reddit_info = RedditService.get_subreddit_info("CryptoCurrency")
        except Exception as e:
            self.log(workflow, f"Reddit info failed: {e}", level="WARNING")
            
        news_headlines = NewsIntelligenceService.fetch_latest_narratives(query)
        
        # 2. Synthesize Narrative via ReasoningService
        narrative_summary = self.synthesize_narrative(query, tweets, reddit_info, news_headlines)
        
        self.log(workflow, f"Narrative Synthesis Complete: {narrative_summary.get('overall_sentiment', 'UNKNOWN')}")
        
        return {
            "status": "SUCCESS",
            "narrative_report": narrative_summary,
            "raw_signals_count": len(tweets) + len(news_headlines) + (1 if reddit_info else 0)
        }

    def synthesize_narrative(self, query, tweets, reddit_info, news_headlines):
        """
        Synthesizes raw social and public news data into a coherent narrative report.
        """
        prompt = f"""
        Analyze the current market narrative for '{query}' based on the following signals:
        
        TWEETS (X):
        {tweets}
        
        REDDIT INFO:
        {reddit_info}
        
        NEWS HEADLINES:
        {news_headlines}
        
        Provide a JSON response ONLY with the following structure:
        {{
            "overall_sentiment": "BULLISH/BEARISH/NEUTRAL",
            "dominant_narrative": "One sentence summary of the main narrative",
            "key_risk_factors": ["risk1", "risk2"],
            "momentum_score": <integer 0-100>
        }}
        """
        
        response_text = ReasoningService.generate_response(prompt)
        try:
            clean_text = response_text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_text)
        except Exception as e:
            self.log(None, f"Narrative Parsing Failed: {e}", level="ERROR")
            return {
                "overall_sentiment": "NEUTRAL",
                "dominant_narrative": "Failed to synthesize narrative.",
                "key_risk_factors": [],
                "momentum_score": 50
            }

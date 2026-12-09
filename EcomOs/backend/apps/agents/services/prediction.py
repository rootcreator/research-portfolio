import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class PolymarketService:
    """
    Service for Polymarket Prediction Market integration.
    Used for odds ingestion and geopolitical hedging.
    """
    BASE_URL = "https://gamma-api.polymarket.com"

    @staticmethod
    def get_market_odds(query):
        """Searches for prediction markets and returns their current odds."""
        url = f"{PolymarketService.BASE_URL}/markets"
        params = {"active": "true", "search": query}
        
        try:
            response = requests.get(url, params=params)
            if response.status_code == 200:
                markets = response.json()
                return [
                    {
                        "question": m['question'],
                        "odds": m['outcomePrices'],
                        "liquidity": m['liquidity']
                    }
                    for m in markets[:5]
                ]
            return []
        except Exception as e:
            logger.error(f"Polymarket Odds Failed: {str(e)}")
            return []

    @staticmethod
    def analyze_event_probability(question_fragment):
        """
        Analyzes the market probability of a specific real-world event.
        """
        markets = PolymarketService.get_market_odds(question_fragment)
        if not markets:
            return None
            
        # Example logic: extract probability from the first matching market
        primary_market = markets[0]
        return {
            "event": primary_market['question'],
            "probability": primary_market['odds'][0], # Assuming binary 'Yes' price
            "source": "Polymarket"
        }

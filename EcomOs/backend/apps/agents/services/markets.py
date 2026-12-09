import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class CoinGeckoService:
    """
    Agentic Market Data Service.
    Replaces Moralis with free CoinGecko API for reliable token pricing.
    """
    BASE_URL = "https://api.coingecko.com/api/v3"

    @staticmethod
    def get_token_price(token_id="usd-coin"):
        """Fetches the real-time USD price of a token by its CoinGecko ID."""
        url = f"{CoinGeckoService.BASE_URL}/simple/price"
        params = {
            "ids": token_id,
            "vs_currencies": "usd",
            "include_24hr_change": "true"
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            price_data = data.get(token_id, {})
            return {
                "usdPrice": price_data.get('usd', 1.0),
                "change_24h": price_data.get('usd_24h_change', 0.0),
                "source": "CoinGecko"
            }
        except Exception as e:
            logger.error(f"CoinGecko Price Failed: {e}")
            raise

    @staticmethod
    def get_trending_coins():
        """Fetches the current top-7 trending coins on CoinGecko."""
        url = f"{CoinGeckoService.BASE_URL}/search/trending"
        try:
            response = requests.get(url, timeout=10)
            items = response.json().get('coins', [])
            return [item['item']['name'] for item in items]
        except Exception as e:
            logger.error(f"CoinGecko Trending Failed: {e}")
            raise

class AlpacaService:
    """Placeholder for Equities data (Stock market)."""
    @staticmethod
    def get_stock_price(symbol):
        if not getattr(settings, 'ALPACA_API_KEY', None) or 'placeholder' in settings.ALPACA_API_KEY or 'your_' in settings.ALPACA_API_KEY:
            raise ValueError("ALPACA_API_KEY is missing or invalid.")
        
        url = f"https://data.alpaca.markets/v2/stocks/{symbol}/quotes/latest"
        headers = {
            "APCA-API-KEY-ID": settings.ALPACA_API_KEY,
            "APCA-API-SECRET-KEY": settings.ALPACA_SECRET_KEY
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            quote = data.get('quote', {})
            return {"symbol": symbol, "price": quote.get('ap', 0.0), "status": "LIVE"}
        except Exception as e:
            logger.error(f"Alpaca API Failed: {e}")
            raise

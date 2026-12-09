import requests
import logging

logger = logging.getLogger(__name__)

class CoinGeckoService:
    """
    Service to interact with the CoinGecko Public API.
    Provides token metadata, pricing, and market cap data.
    """
    BASE_URL = "https://api.coingecko.com/api/v3"

    @staticmethod
    def get_price(coin_ids, vs_currencies="usd"):
        """Fetches current prices for a list of coins."""
        url = f"{CoinGeckoService.BASE_URL}/simple/price"
        params = {
            "ids": ",".join(coin_ids),
            "vs_currencies": vs_currencies,
            "include_market_cap": "true",
            "include_24hr_vol": "true",
            "include_24hr_change": "true"
        }
        
        try:
            response = requests.get(url, params=params)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"CoinGecko Connection Failed: {str(e)}")
            return None

    @staticmethod
    def get_trending():
        """Fetches trending search items on CoinGecko."""
        url = f"{CoinGeckoService.BASE_URL}/search/trending"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"CoinGecko Trending Failed: {str(e)}")
            return None

    @staticmethod
    def get_token_metadata(coin_id):
        """Fetches detailed metadata for a specific coin."""
        url = f"{CoinGeckoService.BASE_URL}/coins/{coin_id}"
        params = {
            "localization": "false",
            "tickers": "false",
            "market_data": "true",
            "community_data": "true",
            "developer_data": "false",
            "sparkline": "false"
        }
        
        try:
            response = requests.get(url, params=params)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"CoinGecko Metadata Failed: {str(e)}")
            return None

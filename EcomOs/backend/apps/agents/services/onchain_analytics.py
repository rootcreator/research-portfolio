import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class MoralisAnalyticsService:
    """
    Service for deep-onchain analytics via Moralis.
    Handles token balances, NFT tracking, and wallet indexing.
    """
    BASE_URL = "https://deep-index.moralis.io/api/v2"

    @staticmethod
    def get_wallet_token_balances(address, chain="eth"):
        if not getattr(settings, 'MORALIS_API_KEY', None) or 'placeholder' in settings.MORALIS_API_KEY or 'your_' in settings.MORALIS_API_KEY:
            raise ValueError("MORALIS_API_KEY is missing or invalid.")
            
        url = f"{MoralisAnalyticsService.BASE_URL}/{address}/erc20"
        headers = {"X-API-Key": settings.MORALIS_API_KEY}
        params = {"chain": chain}
        
        try:
            response = requests.get(url, headers=headers, params=params)
            return response.json()
        except Exception as e:
            logger.error(f"Moralis Token Balances Failed: {str(e)}")
            return []

class DuneAnalyticsService:
    """
    Service for executing and fetching custom SQL-based blockchain queries via Dune.
    """
    BASE_URL = "https://api.dune.com/api/v1"

    @staticmethod
    def get_query_results(query_id):
        if not settings.DUNE_API_KEY or 'placeholder' in settings.DUNE_API_KEY or 'your_' in settings.DUNE_API_KEY:
            raise ValueError("DUNE_API_KEY is missing or invalid.")
            
        url = f"{DuneAnalyticsService.BASE_URL}/query/{query_id}/results"
        headers = {"X-Dune-API-Key": settings.DUNE_API_KEY}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Dune Query Failed: {str(e)}")
            return {}

class DeBankService:
    """
    Service for cross-chain DeFi portfolio tracking.
    """
    @staticmethod
    def get_user_portfolio(address):
        """Fetches the complete DeFi portfolio for an address."""
        if not getattr(settings, 'DEBANK_API_KEY', None) or 'placeholder' in settings.DEBANK_API_KEY or 'your_' in settings.DEBANK_API_KEY:
            raise ValueError("DEBANK_API_KEY is missing or invalid.")
            
        url = f"https://pro-openapi.debank.com/v1/user/total_balance"
        headers = {"AccessKey": settings.DEBANK_API_KEY}
        params = {"id": address}
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return {
                "total_usd_value": data.get("total_usd_value", 0.0),
                "chains_count": len(data.get("chain_list", [])),
                "status": "DIVERSIFIED" if len(data.get("chain_list", [])) > 2 else "CONCENTRATED"
            }
        except Exception as e:
            logger.error(f"DeBank API Failed: {e}")
            raise

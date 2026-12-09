import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class FinancialService:
    """
    Service for Financial Modeling Prep (FMP).
    Provides SEC filings, earnings, and institutional fundamental data.
    """
    BASE_URL = "https://financialmodelingprep.com/api/v3"

    @staticmethod
    def _get(path, params=None):
        if not params:
            params = {}
        params["apikey"] = settings.FMP_API_KEY
        
        try:
            response = requests.get(f"{FinancialService.BASE_URL}/{path}", params=params)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            logger.error(f"FMP API Failed ({path}): {str(e)}")
            return []

    @staticmethod
    def get_sec_filings(symbol):
        """Fetches recent SEC filings for a company."""
        return FinancialService._get(f"sec_filings/{symbol}")

    @staticmethod
    def get_earnings_surprises(symbol):
        """Fetches earnings surprises history."""
        return FinancialService._get(f"earnings-surprises/{symbol}")

    @staticmethod
    def get_company_profile(symbol):
        """Fetches high-level company fundamentals."""
        result = FinancialService._get(f"profile/{symbol}")
        return result[0] if result else {}

    @staticmethod
    def get_market_risk_premium():
        """Fetches market risk premium data for macro analysis."""
        return FinancialService._get("market_risk_premium")

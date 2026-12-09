import os
import django
import sys
from dotenv import load_dotenv

# Set up Django environment
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(backend_dir)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv(os.path.join(backend_dir, ".env"))
django.setup()

from django.conf import settings
from apps.agents.services.onchain_analytics import DuneAnalyticsService, DeBankService, MoralisAnalyticsService
from apps.agents.services.markets import CoinGeckoService, AlpacaService
from apps.agents.services.social import TwitterService, RedditService, NewsIntelligenceService
from apps.agents.services.openrouter import OpenRouterService
from apps.treasury.circle_integration import CircleAgentStack

def check_service(service_name, func, *args, **kwargs):
    print(f"\n[*] Testing {service_name}...")
    try:
        res = func(*args, **kwargs)
        print(f"[+] {service_name} Success!")
        safe_response = str(res)[:200].encode('ascii', 'ignore').decode('ascii')
        print(f"    Response: {safe_response}")
    except Exception as e:
        print(f"[-] {service_name} Failed: {e}")

if __name__ == "__main__":
    print("==================================================")
    print("          External API Integration Test           ")
    print("==================================================")

    # 1. CoinGecko
    check_service("CoinGecko (USD Price)", CoinGeckoService.get_token_price, "usd-coin")
    check_service("CoinGecko (Trending)", CoinGeckoService.get_trending_coins)

    # 2. Alpaca
    check_service("Alpaca Stock Quote", AlpacaService.get_stock_price, "AAPL")

    # 3. Dune Analytics (using query ID 1258228 or similar)
    check_service("Dune Analytics Query", DuneAnalyticsService.get_query_results, 1258228)

    # 4. DeBank
    dummy_address = "0x41C7C09bA9766e47fB98F64d581e9A47287e2D79"
    check_service("DeBank Portfolio", DeBankService.get_user_portfolio, dummy_address)
    check_service("Moralis Token Balances", MoralisAnalyticsService.get_wallet_token_balances, dummy_address)

    # 5. Twitter (RapidAPI)
    check_service("Twitter (RapidAPI) Search", TwitterService.search_tweets, "USDC")

    # 6. Reddit (RapidAPI)
    check_service("Reddit (RapidAPI) Info", RedditService.get_subreddit_info, "CryptoCurrency")

    # 7. News Intelligence (Google News RSS)
    check_service("Google News RSS", NewsIntelligenceService.fetch_latest_narratives, "USDC")

    # 8. OpenRouter
    messages = [{"role": "user", "content": "Hello, respond with 'OK'."}]
    check_service("OpenRouter Chat Completion", OpenRouterService.chat_completion, messages)

    # 9. Circle Wallet Creation
    check_service("Circle Wallet Creation", CircleAgentStack.create_agent_wallet, agent_id="test-agent", name="Test Wallet")

    print("\n==================================================")
    print("                   Tests Done                     ")
    print("==================================================")

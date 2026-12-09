import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import django
from dotenv import load_dotenv

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from apps.governance.services.safety import SafetyService
from apps.agents.services.markets import CoinGeckoService
from apps.agents.services.social import TwitterService, RedditService
from apps.agents.services.intelligence import ReasoningService

def run_diagnostic():
    print("=== EcomOs Full System Diagnostic ===")
    
    # 1. Check Brain (Reasoning)
    print("\n[1/4] Testing Brain (Reasoning + RAG)...")
    try:
        thought = ReasoningService.generate_response("Explain how USDC gas works on Arc.", context_query="USDC gas Arc")
        print(f"Agent Thought: {thought[:100]}...")
    except Exception as e:
        print(f"[-] Brain Error: {e}")
    
    # 2. Check Eyes (CoinGecko Price Feed)...
    print("\n[2/4] Testing Eyes (CoinGecko Price Feed)...")
    try:
        price_data = CoinGeckoService.get_token_price("usd-coin")
        if price_data:
            print(f"USDC Price: ${price_data.get('usdPrice', 'N/A')} (Source: {price_data.get('source')})")
        else:
            print("[-] Eyes Error: Could not fetch price")
    except Exception as e:
        print(f"[-] Eyes Error: {e}")
    
    # 3. Check Social Senses (Twitter/Reddit)
    print("\n[3/4] Testing Social Senses...")
    try:
        tweets = TwitterService.search_tweets("Arc Network")
        if tweets:
            print(f"Recent Tweet text: {tweets[0]['text'][:100]}...")
        else:
            print("[-] Social Error: No recent tweets found or API rejected request.")
    except Exception as e:
        print(f"[-] Social Error: {e}")
    
    # 4. Check Shield (Safety/TRM)
    print("\n[4/4] Testing Shield (Safety Screening)...")
    try:
        is_clean, details = SafetyService.screen_address("0x690B9A9E9aa1C9dB991C7721a92d351Db4FaC990")
        print(f"Is Clean: {is_clean} (Details: {details})")
    except Exception as e:
        print(f"[-] Shield Error: {e}")

    print("\n=== Diagnostic Complete ===")
    print("Note: If you see Errors, check your API keys and quotas in the .env file.")

if __name__ == "__main__":
    run_diagnostic()

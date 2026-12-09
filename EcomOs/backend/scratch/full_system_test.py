import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import django
import json
from decimal import Decimal
from dotenv import load_dotenv

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from apps.treasury.models import Wallet
from apps.treasury.services.alchemy import AlchemyService
from apps.agents.services.markets import CoinGeckoService
from apps.agents.services.social import NewsIntelligenceService
from apps.governance.services.safety import SafetyService
from apps.agents.services.intelligence import ReasoningService

def run_full_test():
    print("--- EcomOs Hybrid Stack: Full System Test ---")

    # PHASE 1: Treasury Sync
    print("\n[PHASE 1] Checking Treasury Sync (Alchemy/Arc)...")
    wallets = Wallet.objects.all()
    if not wallets:
        print("[-] No wallets found in database. Run reset_treasury.py first.")
    else:
        for wallet in wallets:
            print(f"[*] Wallet: {wallet.name} | Balance: {wallet.balance} {wallet.asset}")
    
    # PHASE 2: Market Data
    print("\n[PHASE 2] Fetching Live Market Data (CoinGecko)...")
    usdc_data = CoinGeckoService.get_token_price("usd-coin")
    print(f"[+] USDC Price: ${usdc_data['usdPrice']} (Source: {usdc_data['source']})")

    # PHASE 3: Narrative Intelligence
    print("\n[PHASE 3] Analyzing Global Narratives (News RSS + Groq)...")
    headlines = NewsIntelligenceService.fetch_latest_narratives("cryptocurrency")
    res = NewsIntelligenceService.analyze_narrative(headlines)
    
    # Handle both tuple and single return if logic changes
    sentiment, confidence, narrative = res if isinstance(res, tuple) else ("NEUTRAL", 0.5, "Offline")
    
    print(f"[+] Sentiment: {sentiment} ({confidence*100}% confidence)")
    print(f"[+] Narrative Summary: {str(narrative)[:200]}...")

    # PHASE 4: Security Oracle
    print("\n[PHASE 4] Testing Security Oracle (Groq Llama 3 Audit)...")
    is_safe, audit = SafetyService.simulate_transaction(
        from_address="0x41C7C09bA9766e47fB98F64d581e9A47287e2D79",
        to_address="0xd1532BFdd8569d785791B74ba570b4BA6E99aa54",
        value=500.0
    )
    print(f"[+] Security Decision: {'PASSED' if is_safe else 'BLOCKED'}")
    
    if isinstance(audit, dict):
        print(f"[+] Reason: {audit.get('reason', 'Unknown')}")
    else:
        print(f"[+] Message: {audit}")

    # PHASE 5: Autonomous Brain
    print("\n[PHASE 5] The Deep Think (OpenRouter Gemini Flash)...")
    prompt = f"""
    Context:
    - Market Sentiment: {sentiment}
    - Narrative: {narrative}
    - Treasury: {wallets.count()} wallets active.
    
    Based on this, what is your strategic recommendation for the next 24 hours of autonomous operation?
    """
    strategy = ReasoningService.generate_response(prompt)
    print(f"\n[MASTER STRATEGY]:\n{strategy}")

    print("\n--- Full System Test Complete ---")

if __name__ == "__main__":
    run_full_test()

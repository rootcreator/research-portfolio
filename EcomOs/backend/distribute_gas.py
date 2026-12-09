import os
import django
from decimal import Decimal
from dotenv import load_dotenv

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from apps.treasury.services.execution import ArcExecutionService
from apps.treasury.models import Wallet

def distribute():
    print("--- AgentOS Auto-Gas Distributor ---")
    
    # 1. Target Wallets to Fund
    targets = [
        os.getenv('AGENT_EURC_WALLET'),
        os.getenv('AGENT_FEE_COLLECTOR_WALLET')
    ]
    
    # Filter out empty targets
    targets = [t for t in targets if t]
    
    if not targets:
        print("[-] No target wallets found in .env. Skipping.")
        return

    print(f"[*] Found {len(targets)} wallets needing gas.")

    # 2. Execute Transfers (1.0 USDC each)
    amount = Decimal('1.0')
    
    for recipient in targets:
        print(f"\n[*] Funding {recipient} with {amount} USDC...")
        try:
            # We use the Primary Operator's key (from .env) to sign this
            res = ArcExecutionService.send_usdc(
                to_address=recipient,
                amount_usdc=amount
            )
            if res['status'] == 'SUCCESS':
                print(f"[+] Success! Gas Sent. Hash: {res['tx_hash']}")
            else:
                print(f"[-] Failed: {res['reason']}")
        except Exception as e:
            print(f"[-] Failed to fund {recipient}: {e}")

    print("\n--- ✅ Gas Distribution Complete ---")
    print("Your agents are now powered up and ready to sign transactions.")

if __name__ == "__main__":
    distribute()

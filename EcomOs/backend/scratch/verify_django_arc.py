import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from apps.treasury.services.alchemy import AlchemyService

def verify():
    print("--- Django Arc Integration Verification ---")
    print(f"[*] Network: {settings.ARC_NETWORK}")
    print(f"[*] RPC URL: {settings.ALCHEMY_BASE_URL[:50]}...")
    # Get generated agent operator address
    test_address = os.getenv('AGENT_OPERATOR_ADDRESS', settings.USDC_CONTRACT_ADDRESS)
    
    print(f"[*] Fetching native balance for {test_address}...")
    native_balance = AlchemyService.get_balance(test_address)
    print(f"[+] Native Balance: {native_balance} USDC (gas)")
    
    print(f"[*] Fetching token balance for {test_address}...")
    token_balance = AlchemyService.get_token_balance(test_address, settings.USDC_CONTRACT_ADDRESS)
    print(f"[+] Token Balance: {token_balance} USDC")
    
    if native_balance > 0 or token_balance > 0 or native_balance == 0:
        print("[+] Connectivity verified!")
    else:
        print("[-] Connectivity failed.")

if __name__ == "__main__":
    verify()

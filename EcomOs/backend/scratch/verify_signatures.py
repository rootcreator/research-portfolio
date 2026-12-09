import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import django
import sys

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.treasury.services.execution import SwapExecutionService, ArcExecutionService
from apps.treasury.services.polymarket import PolymarketService
from apps.treasury.services.aave import AaveExecutionService

def test_polymarket_signature():
    print("\n--- Testing Polymarket EIP-712 Signature ---")
    result = PolymarketService.place_order(token_id="123456", price=0.5, size=100, side="BUY")
    if result.get("status") == "SUCCESS":
        print("[+] Polymarket Signature Generated Successfully!")
        print(f"Signature: {result['signature'][:64]}...")
    else:
        print(f"[-] Polymarket Failed: {result.get('reason')}")


def test_web3_tx_signing():
    print("\n--- Testing Web3 Transaction Signing (Swap/Aave) ---")
    
    # We will simulate the internal `_sign_and_broadcast` by intercepting the broadcast
    # because we don't want to actually send a dummy transaction to the network.
    
    tx_params = {
        'to': '0x0000000000000000000000000000000000000000',
        'data': '0x',
        'value': 0,
        'gasPrice': 1000000000, # 1 gwei
        'gas': 21000
    }
    
    from web3 import Web3
    from eth_account import Account
    from django.conf import settings
    
    private_key = os.getenv('AGENT_OPERATOR_PRIVATE_KEY')
    account = Account.from_key(private_key)
    w3 = Web3(Web3.HTTPProvider(settings.ETH_RPC_URL))
    
    tx_params['nonce'] = 0
    tx_params['chainId'] = 1 # Dummy chainId for test
    
    try:
        signed_tx = w3.eth.account.sign_transaction(tx_params, private_key=private_key)
        print("[+] Web3 Standard Transaction Signed Successfully!")
        print(f"Tx Hash: {signed_tx.hash.hex()}")
    except Exception as e:
        print(f"[-] Web3 Signing Failed: {e}")

if __name__ == "__main__":
    print("Starting Cryptographic Signature Verification...")
    test_polymarket_signature()
    test_web3_tx_signing()
    print("\n--- Verification Complete ---")

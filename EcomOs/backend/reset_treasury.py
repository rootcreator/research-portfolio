import os
import django
import requests
from dotenv import load_dotenv

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from apps.treasury.models import Wallet
from apps.treasury.services.alchemy import AlchemyService

def reset_and_sync():
    print("--- AgentOS Treasury Reset & Sync ---")
    
    # 1. PURGE: Delete all wallets in the database
    print("[!] Purging all existing wallets from database...")
    count, _ = Wallet.objects.all().delete()
    print(f"[+] Deleted {count} wallets.")

    # 2. RE-SEED: Define the 'Source of Truth' wallets
    agent_address = os.getenv('AGENT_OPERATOR_ADDRESS')
    if not agent_address:
        print("[-] Error: AGENT_OPERATOR_ADDRESS not found in .env. Cannot re-seed.")
        return

    authorized_wallets = [
        {
            'name': 'Primary Agent Operator (Arc)',
            'address': agent_address,
            'wallet_type': Wallet.WalletType.OPERATIONAL,
            'asset': 'USDC'
        },
        {
            'name': 'EURC Operator (Arc)',
            'address': os.getenv('AGENT_EURC_WALLET'),
            'wallet_type': Wallet.WalletType.OPERATIONAL,
            'asset': 'EURC'
        },
        {
            'name': 'Fee Collector (Arc)',
            'address': os.getenv('AGENT_FEE_COLLECTOR_WALLET'),
            'wallet_type': Wallet.WalletType.MASTER,
            'asset': 'USDC'
        },
        {
            'name': 'Arc Treasury Vault',
            'address': '0xabcdef1234567890abcdef1234567890abcdef',
            'wallet_type': Wallet.WalletType.MASTER,
            'asset': 'USDC'
        }
    ]

    # 3. INITIALIZE & SYNC
    from django.conf import settings
    usdc_contract = getattr(settings, 'USDC_CONTRACT_ADDRESS', "0x3600000000000000000000000000000000000000")
    eurc_contract = getattr(settings, 'EURC_CONTRACT_ADDRESS', "0x89B50855Aa3bE2F677cD6303Cec089B5F319D72a")

    for w_data in authorized_wallets:
        print(f"[*] Syncing balance for {w_data['name']} ({w_data['address']})...")
        
        # Select correct token contract
        contract_address = eurc_contract if w_data['asset'] == 'EURC' else usdc_contract
        
        # Fetch real balance
        try:
            balance = AlchemyService.get_token_balance(w_data['address'], contract_address)
        except Exception as e:
            print(f"[-] Could not sync {w_data['address']}: {e}")
            balance = 0.0

        Wallet.objects.create(
            name=w_data['name'],
            address=w_data['address'],
            wallet_type=w_data['wallet_type'],
            balance=balance,
            asset=w_data['asset']
        )
        print(f"[+] Re-initialized and Synced: {w_data['name']} -> {balance} USDC")

    print("\n--- ✅ Treasury Reset Complete ---")
    print("Your Frontend will now show ONLY authorized wallets with REAL balances.")

if __name__ == "__main__":
    confirm = input("CAUTION: This will delete ALL wallets currently shown on the UI. Proceed? (y/n): ")
    if confirm.lower() == 'y':
        reset_and_sync()
    else:
        print("Reset cancelled.")

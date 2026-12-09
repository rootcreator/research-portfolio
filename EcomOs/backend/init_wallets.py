import os
import django
from dotenv import load_dotenv

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from apps.treasury.models import Wallet

# Arc Testnet Configuration
# USDC Contract: 0x3600000000000000000000000000000000000000
# Network: Arc Testnet (5042002)

# Get generated agent operator address or fallback to placeholder
agent_address = os.getenv('AGENT_OPERATOR_ADDRESS', '0x1234567890abcdef1234567890abcdef12345678')

wallets = [
    {
        'name': 'Primary Agent Operator (Arc)',
        'address': agent_address,
        'wallet_type': Wallet.WalletType.OPERATIONAL,
        'balance': 0.0,
        'asset': 'USDC'
    },
    {
        'name': 'Arc Treasury Vault',
        'address': '0xabcdef1234567890abcdef1234567890abcdef',
        'wallet_type': Wallet.WalletType.MASTER,
        'balance': 0.0,
        'asset': 'USDC'
    }
]

print(f"Initializing wallets for Arc Testnet (Operator: {agent_address})...")
for wallet_data in wallets:
    wallet, created = Wallet.objects.get_or_create(
        address=wallet_data['address'],
        defaults={
            'name': wallet_data['name'],
            'wallet_type': wallet_data['wallet_type'],
            'balance': wallet_data['balance'],
            'asset': wallet_data['asset']
        }
    )
    if created:
        print(f"Created wallet: {wallet.name} ({wallet.address})")
    else:
        # Update existing wallet metadata
        wallet.name = wallet_data['name']
        wallet.asset = wallet_data['asset']
        wallet.save()
        print(f"Verified wallet: {wallet.name}")

import uuid
import logging
import os
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

# Settings from Configuration
CIRCLE_API_KEY = settings.CIRCLE_API_KEY
CIRCLE_BASE_URL = settings.CIRCLE_BASE_URL
ENTITY_SECRET_REF = settings.CIRCLE_ENTITY_SECRET_REF
ARC_NETWORK = settings.ARC_NETWORK

class CircleAgentStack:
    """
    Live implementation of the Circle Agent Stack SDK.
    Interfaces directly with Circle's Programmable Wallets on the Arc Testnet.
    """
    
    @staticmethod
    def get_entity_secret_ciphertext():
        """
        Fetches the Entity Public Key and encrypts the raw entity secret dynamically.
        """
        api_key = settings.CIRCLE_API_KEY
        base_url = settings.CIRCLE_BASE_URL
        raw_secret = settings.CIRCLE_ENTITY_SECRET
        
        if not api_key or 'placeholder' in api_key or 'your_' in api_key:
            raise ValueError("CIRCLE_API_KEY is missing or invalid.")
        if not raw_secret or 'placeholder' in raw_secret or 'your_' in raw_secret:
            raise ValueError("CIRCLE_ENTITY_SECRET is missing or invalid.")
            
        # 1. Fetch public key
        url = f"{base_url}/v1/w3s/config/entity/publicKey"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        pem_key = response.json()["data"]["publicKey"]
        
        # 2. Encrypt using cryptography
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives import hashes
        import base64
        
        entity_secret_bytes = bytes.fromhex(raw_secret)
        public_key = serialization.load_pem_public_key(pem_key.encode('utf-8'))
        ciphertext = public_key.encrypt(
            entity_secret_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return base64.b64encode(ciphertext).decode('utf-8')
        
    @staticmethod
    def create_agent_wallet(agent_id, name):
        """
        Registers a new Developer-Controlled Wallet on Arc Testnet.
        """
        idempotency_key = str(uuid.uuid4())
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {CIRCLE_API_KEY}"
        }
        
        ciphertext = CircleAgentStack.get_entity_secret_ciphertext()
        wallet_set_id = settings.CIRCLE_WALLET_SET_ID
        if not wallet_set_id or 'placeholder' in wallet_set_id or 'your_' in wallet_set_id:
            raise ValueError("CIRCLE_WALLET_SET_ID is missing or invalid.")
            
        payload = {
            "idempotencyKey": idempotency_key,
            "accountType": "SCA",
            "blockchains": [ARC_NETWORK],
            "count": 1,
            "walletSetId": wallet_set_id,
            "entitySecretCiphertext": ciphertext,
            "metadata": [
                {
                    "agentId": str(agent_id),
                    "name": name
                }
            ]
        }
        try:
                
            response = requests.post(
                f"{CIRCLE_BASE_URL}/v1/w3s/developer/wallets", 
                json=payload, 
                headers=headers
            )
            
            if response.status_code == 201 or response.status_code == 200:
                data = response.json()
                wallet = data['data']['wallets'][0]
                return {
                    "id": wallet['id'],
                    "address": wallet['address'],
                    "blockchain": wallet['blockchain'],
                    "status": "LIVE",
                    "network": ARC_NETWORK
                }
            else:
                logger.error(f"Circle API Error: {response.text}")
                raise ValueError(f"Circle Wallet Creation Failed: {response.text}")
                
        except Exception as e:
            logger.error(f"Circle Connection Failed: {str(e)}")
            raise

    @staticmethod
    def execute_transfer(wallet_id, destination_address, amount, asset='USDC'):
        """
        Executes a live USDC transfer on the Arc Network.
        """
        idempotency_key = str(uuid.uuid4())
        
        if not CIRCLE_API_KEY or 'placeholder' in CIRCLE_API_KEY or 'your_' in CIRCLE_API_KEY:
            raise ValueError("CIRCLE_API_KEY is missing or invalid.")
            
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {CIRCLE_API_KEY}"
        }
            
        # Fetch balances of the wallet to dynamically resolve the tokenId for this asset
        balance_url = f"{CIRCLE_BASE_URL}/v1/w3s/wallets/{wallet_id}/balances"
        try:
            b_resp = requests.get(balance_url, headers=headers, timeout=10)
            b_resp.raise_for_status()
            balances = b_resp.json().get('data', {}).get('tokenBalances', [])
            token_id = None
            for b in balances:
                token_info = b.get('token', {})
                if token_info.get('symbol') == asset:
                    token_id = token_info.get('id')
                    break
            if not token_id:
                raise ValueError(f"Asset {asset} has zero or missing balance in wallet {wallet_id}.")
        except Exception as e:
            logger.error(f"Failed to fetch balances for tokenId resolution: {e}")
            raise

        ciphertext = CircleAgentStack.get_entity_secret_ciphertext()
        payload = {
            "idempotencyKey": idempotency_key,
            "entitySecretCiphertext": ciphertext,
            "walletId": wallet_id,
            "destinationAddress": destination_address,
            "amounts": [str(amount)],
            "feeLevel": "MEDIUM",
            "tokenId": token_id
        }
        
        try:
            logger.info(f"Circle API: Executing live transfer from {wallet_id}")
            response = requests.post(
                f"{CIRCLE_BASE_URL}/v1/w3s/developer/transactions/transfer", 
                json=payload, 
                headers=headers
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                tx = data['data']
                return {
                    "id": tx['id'],
                    "hash": tx.get('txHash', 'PENDING'),
                    "status": tx['status'],
                    "network": ARC_NETWORK
                }
            else:
                logger.error(f"Circle Transfer Error: {response.text}")
                raise ValueError(f"Circle Transfer Failed: {response.text}")
                
        except Exception as e:
            logger.error(f"Circle Transfer Failed: {str(e)}")
            raise

    @staticmethod
    def _get_dev_fallback(agent_id):
        """Standardized fallback for development without API keys."""
        return {
            "id": f"dev-wallet-{uuid.uuid4().hex[:8]}",
            "address": f"0x{uuid.uuid4().hex[:40]}",
            "blockchain": ARC_NETWORK,
            "status": "DEV_MODE"
        }

    @staticmethod
    def _get_tx_fallback(wallet_id, amount):
        """Standardized fallback for transactions in dev mode."""
        return {
            "id": str(uuid.uuid4()),
            "hash": f"0x{uuid.uuid4().hex}",
            "status": "COMPLETE_DEV",
            "network": ARC_NETWORK
        }

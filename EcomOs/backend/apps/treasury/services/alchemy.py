import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class AlchemyService:
    """
    Service for interacting with the Arc Network via Alchemy RPC.
    Handles balances, transaction history, and contract state.
    """
    
    @staticmethod
    def _post_rpc(method, params):
        """Helper to send JSON-RPC requests to Alchemy."""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params
        }
        
        try:
            response = requests.post(settings.ALCHEMY_BASE_URL, json=payload)
            if response.status_code == 200:
                result = response.json()
                if 'error' in result:
                    logger.error(f"Alchemy RPC Error: {result['error']}")
                    return None
                return result['result']
            else:
                logger.error(f"Alchemy Connection Failed: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Alchemy Exception: {str(e)}")
            return None

    @staticmethod
    def get_balance(address):
        """Fetches the native token balance for an address."""
        result = AlchemyService._post_rpc("eth_getBalance", [address, "latest"])
        if result:
            # Convert from Wei (hex) to Ether
            return int(result, 16) / 10**18
        return 0.0

    @staticmethod
    def get_token_balance(address, token_address):
        """Fetches the ERC-20 token balance (e.g., USDC)."""
        # ERC-20 balanceOf signature: 0x70a08231 + padded address
        data = f"0x70a08231{address[2:].zfill(64)}"
        
        result = AlchemyService._post_rpc("eth_call", [
            {"to": token_address, "data": data},
            "latest"
        ])
        
        if result:
            # Convert from hex to float (assuming 6 decimals for USDC on Arc)
            return int(result, 16) / 10**6
        return 0.0

    @staticmethod
    def get_recent_transactions(address):
        """Retrieves recent transaction history for an address."""
        # Note: Standard eth_RPC doesn't have a direct 'get_history'.
        # Alchemy provides 'alchemy_getAssetTransfers' for this.
        params = [{
            "fromBlock": "0x0",
            "toBlock": "latest",
            "fromAddress": address,
            "category": ["external", "erc20"],
            "withMetadata": True,
            "excludeZeroValue": True,
            "maxCount": "0xa" # Last 10
        }]
        
        result = AlchemyService._post_rpc("alchemy_getAssetTransfers", params)
        if result and 'transfers' in result:
            return result['transfers']
        return []

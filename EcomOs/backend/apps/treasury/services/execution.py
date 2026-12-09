import requests
import logging
import os
from django.conf import settings
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_typed_data
from apps.treasury.services.account import TreasuryAccountService

logger = logging.getLogger(__name__)

# Central execution services for treasury operations.

class SwapExecutionService:
    """
    Service for best-execution swaps using 0x API and Li.Fi for bridging.
    """
    
    @staticmethod
    def get_quote(sell_token, buy_token, sell_amount):
        """Fetches a swap quote from 0x API."""
        url = "https://api.0x.org/swap/v1/quote"
        headers = {"0x-api-key": settings.ZEROEX_API_KEY}
        params = {
            "sellToken": sell_token,
            "buyToken": buy_token,
            "sellAmount": sell_amount
        }
        
        try:
            if settings.ZEROEX_API_KEY == '0x_key_placeholder':
                return {"price": "1.0", "estimated_gas": "100000"}
                
            response = requests.get(url, params=params, headers=headers)
            return response.json()
        except Exception as e:
            logger.error(f"0x Quote Failed: {str(e)}")
            return None

    @staticmethod
    def get_bridge_route(from_chain, to_chain, token, amount):
        """Fetches a bridging route using Li.Fi."""
        url = "https://li.quest/v1/quote"
        params = {
            "fromChain": from_chain,
            "toChain": to_chain,
            "fromToken": token,
            "toToken": token,
            "fromAmount": amount
        }
        
        try:
            response = requests.get(url, params=params)
            return response.json()
        except Exception as e:
            logger.error(f"Li.Fi Route Failed: {str(e)}")
            return None

    @staticmethod
    def execute_swap(sell_token, buy_token, sell_amount, network='ethereum'):
        """Fetches a 0x quote, signs the transaction, and broadcasts it."""
        quote = SwapExecutionService.get_quote(sell_token, buy_token, sell_amount)
        if not quote or 'to' not in quote:
            return {"status": "FAILED", "reason": "Invalid quote from 0x"}
        
        # 0x /swap/v1/quote returns tx params at the root: to, data, value, gasPrice, gas
        tx_params = {
            'to': quote.get('to'),
            'data': quote.get('data'),
            'value': int(quote.get('value', 0)),
            'gasPrice': int(quote.get('gasPrice', 0)),
            'gas': int(quote.get('gas', 200000)),
        }
        
        return SwapExecutionService._sign_and_broadcast(tx_params, network)

    @staticmethod
    def execute_bridge(from_chain, to_chain, token, amount):
        """Fetches a Li.Fi route, signs the transaction, and broadcasts it."""
        route = SwapExecutionService.get_bridge_route(from_chain, to_chain, token, amount)
        if not route or 'transactionRequest' not in route:
            return {"status": "FAILED", "reason": "Invalid route from Li.Fi"}
            
        tx_req = route['transactionRequest']
        tx_params = {
            'to': tx_req.get('to'),
            'data': tx_req.get('data'),
            'value': int(tx_req.get('value', 0), 16) if isinstance(tx_req.get('value'), str) else int(tx_req.get('value', 0)),
            'gasPrice': int(tx_req.get('gasPrice', 0), 16) if isinstance(tx_req.get('gasPrice'), str) else int(tx_req.get('gasPrice', 0)),
            'gas': int(tx_req.get('gasLimit', 500000), 16) if isinstance(tx_req.get('gasLimit'), str) else int(tx_req.get('gasLimit', 500000)),
        }
        
        return SwapExecutionService._sign_and_broadcast(tx_params, from_chain)

    @staticmethod
    def _sign_and_broadcast(tx_params, network):
        """Helper: resolves account + web3 from TreasuryAccountService, signs, and broadcasts."""
        try:
            account, private_key = TreasuryAccountService.get_operator_account()
            w3 = TreasuryAccountService.get_web3(network)
        except ValueError as e:
            return {"status": "FAILED", "reason": str(e)}

        # Fill in nonce, chainId, and gas defaults
        tx_params['nonce'] = w3.eth.get_transaction_count(account.address)
        tx_params['chainId'] = w3.eth.chain_id
        if not tx_params.get('gasPrice'):
            tx_params['gasPrice'] = w3.eth.gas_price
        if not tx_params.get('gas'):
            tx_params['gas'] = w3.eth.estimate_gas(tx_params)

        try:
            signed_tx = w3.eth.account.sign_transaction(tx_params, private_key=private_key)

            if TreasuryAccountService.is_live():
                tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
                logger.info(f"[LIVE] Transaction Broadcasted on {network}: {tx_hash.hex()}")
                return {"status": "SUCCESS", "tx_hash": tx_hash.hex(), "network": network, "mode": "live"}
            else:
                logger.info(f"[SIM] Would broadcast on {network}. Signed hash: {signed_tx.hash.hex()}")
                return {"status": "SUCCESS", "tx_hash": signed_tx.hash.hex(), "network": network, "mode": "simulation"}
        except Exception as e:
            logger.error(f"Web3 Broadcast Failed: {e}")
            return {"status": "FAILED", "reason": str(e)}
from eth_account import Account
import time

class ArcExecutionService:
    """
    Service for signing and broadcasting transactions to the Arc Testnet.
    Uses USDC as the native gas token.
    """
    
    @staticmethod
    def send_usdc(to_address, amount_usdc):
        """
        Sends native USDC (gas token) to another address on the Arc Testnet.
        Note: Native USDC uses 18 decimals on Arc.
        """
        try:
            from web3 import Web3
            to_address = Web3.to_checksum_address(to_address)
            account, private_key = TreasuryAccountService.get_operator_account()
            w3 = TreasuryAccountService.get_web3('arc')
        except ValueError as e:
            return {"status": "FAILED", "reason": str(e)}

        # 1. Get Nonce
        nonce = w3.eth.get_transaction_count(account.address)

        # 2. Get Gas Price
        gas_price = w3.eth.gas_price

        # 3. Build Transaction (18 decimals for native USDC on Arc)
        amount_wei = int(amount_usdc * 10 ** 18)

        tx = {
            'nonce': nonce,
            'to': to_address,
            'value': amount_wei,
            'gas': 21000,
            'gasPrice': gas_price,
            'chainId': w3.eth.chain_id,
        }

        # 4. Sign Transaction
        signed_tx = w3.eth.account.sign_transaction(tx, private_key=private_key)
        
        # 5. Broadcast Transaction
        if TreasuryAccountService.is_live():
            tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
            logger.info(f"[LIVE] Arc Transaction Sent: {tx_hash.hex()}")
            return {
                "status": "SUCCESS",
                "tx_hash": tx_hash.hex(),
                "explorer_url": f"https://testnet.arcscan.app/tx/{tx_hash.hex()}",
                "mode": "live"
            }
        else:
            logger.info(f"[SIM] Would broadcast Arc Tx: {signed_tx.hash.hex()}")
            return {
                "status": "SUCCESS",
                "tx_hash": signed_tx.hash.hex(),
                "mode": "simulation"
            }

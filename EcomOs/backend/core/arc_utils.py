import os
from web3 import Web3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ArcClient:
    """
    Client for interacting with the Arc blockchain.
    Uses USDC as the native gas token.
    """
    
    def __init__(self):
        self.rpc_url = os.getenv('ARC_RPC_URL')
        if not self.rpc_url:
            raise ValueError("ARC_RPC_URL not found in environment variables.")
        
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self.usdc_address = os.getenv('USDC_CONTRACT_ADDRESS', '0x3600000000000000000000000000000000000000')
        
        # Minimal ERC-20 ABI for USDC
        self.usdc_abi = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "decimals",
                "outputs": [{"name": "", "type": "uint8"}],
                "type": "function"
            }
        ]
        
        self.usdc_contract = self.w3.eth.contract(address=self.w3.to_checksum_address(self.usdc_address), abi=self.usdc_abi)

    def is_connected(self):
        return self.w3.is_connected()

    def get_chain_id(self):
        return self.w3.eth.chain_id

    def get_balance(self, address):
        """
        Returns the USDC balance of the given address.
        Note: On Arc, USDC is both native gas (18 decimals) and ERC-20 (6 decimals).
        This function returns the ERC-20 balance formatted to 6 decimals.
        """
        raw_balance = self.usdc_contract.functions.balanceOf(self.w3.to_checksum_address(address)).call()
        # USDC on Arc ERC-20 has 6 decimals
        return raw_balance / (10**6)

    def get_native_balance(self, address):
        """
        Returns the native USDC balance (used for gas) formatted to 18 decimals.
        """
        raw_balance = self.w3.eth.get_balance(self.w3.to_checksum_address(address))
        return self.w3.from_wei(raw_balance, 'ether')

    def get_gas_price(self):
        """
        Returns the current gas price in USDC (18 decimals).
        """
        return self.w3.eth.gas_price

if __name__ == "__main__":
    client = ArcClient()
    print(f"Connected to Arc: {client.is_connected()}")
    if client.is_connected():
        print(f"Chain ID: {client.get_chain_id()}")
        # Example address (the one from init_wallets.py)
        test_address = "0x1234567890abcdef1234567890abcdef12345678"
        print(f"USDC Balance for {test_address}: {client.get_balance(test_address)}")

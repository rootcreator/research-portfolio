import os
import secrets
from eth_account import Account
from dotenv import load_dotenv, set_key

# Load existing .env
env_path = '.env'
load_dotenv(env_path)

def generate_wallet():
    print("--- Agent Wallet Generator ---")
    
    # Enable Mnemonic generation if needed, but for now simple private key
    Account.enable_unaudited_hdwallet_features()
    
    # Generate a secure private key
    priv = secrets.token_hex(32)
    private_key = "0x" + priv
    
    # Create account from private key
    acct = Account.from_key(private_key)
    address = acct.address
    
    print(f"[+] Generated New Wallet!")
    print(f"[+] Address: {address}")
    print(f"[*] Saving credentials to {env_path}...")
    
    # Save to .env
    set_key(env_path, "AGENT_OPERATOR_ADDRESS", address)
    set_key(env_path, "AGENT_OPERATOR_PRIVATE_KEY", private_key)
    
    print("\n[SUCCESS] Wallet credentials saved.")
    print("--------------------------------------------------")
    print("CRITICAL: Keep your AGENT_OPERATOR_PRIVATE_KEY safe!")
    print("NEVER share it or commit it to GitHub.")
    print("--------------------------------------------------")
    print(f"NEXT STEP: Copy the address {address} and fund it at:")
    print("https://faucet.circle.com (Select Arc Testnet)")
    print("--------------------------------------------------")

if __name__ == "__main__":
    generate_wallet()

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sys
import os
from core.arc_utils import ArcClient

def verify():
    print("--- Arc Testnet Connectivity Verification ---")
    try:
        client = ArcClient()
        print(f"[*] Checking connection to: {client.rpc_url[:50]}...")
        
        if client.is_connected():
            print("[+] Successfully connected to Arc Testnet!")
            chain_id = client.get_chain_id()
            print(f"[+] Chain ID: {chain_id} (Expected: 5042002)")
            
            if chain_id == 5042002:
                print("[+] Chain ID matches Arc Testnet.")
            else:
                print("[!] Warning: Chain ID mismatch!")
            
            gas_price = client.get_gas_price()
            print(f"[+] Current Gas Price: {client.w3.from_wei(gas_price, 'ether')} USDC")
            
            # Check a known address balance (e.g. the USDC contract itself or a faucet)
            usdc_contract_balance = client.get_balance(client.usdc_address)
            print(f"[+] USDC Contract balance (self-check): {usdc_contract_balance} USDC")
            
            print("\n[!] Next Step: Use the Circle Faucet to fund your wallets.")
            print("    Faucet URL: https://faucet.circle.com")
            
        else:
            print("[-] Failed to connect to Arc Testnet. Please check your RPC URL.")
            sys.exit(1)
            
    except Exception as e:
        print(f"[-] Error during verification: {e}")
        sys.exit(1)

if __name__ == "__main__":
    verify()

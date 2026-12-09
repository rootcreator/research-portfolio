from eth_account import Account
import secrets

def generate_wallet(name):
    # Securely generate a new private key
    priv_key = "0x" + secrets.token_hex(32)
    account = Account.from_key(priv_key)
    print(f"\n--- New Wallet Generated: {name} ---")
    print(f"Address: {account.address}")
    print(f"Private Key: {priv_key} (KEEP THIS SECRET!)")
    return account.address, priv_key

if __name__ == "__main__":
    eurc_addr, eurc_key = generate_wallet("EURC Operator")
    fee_addr, fee_key = generate_wallet("Fee Collector")
    
    print("\n[!] COPY THESE TO YOUR .env FILE:")
    print(f"AGENT_EURC_WALLET={eurc_addr}")
    print(f"AGENT_EURC_PRIVATE_KEY={eurc_key}")
    print(f"AGENT_FEE_COLLECTOR_WALLET={fee_addr}")
    print(f"AGENT_FEE_COLLECTOR_PRIVATE_KEY={fee_key}")

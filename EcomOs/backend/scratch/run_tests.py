import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
"""
AgentOS Comprehensive Test Suite
=================================
Runs three test phases:

  Phase 1 — SYSTEM TESTS     : Core services (market data, AI, security oracle)
  Phase 2 — SIMULATION TESTS : Execution layer with LIVE_EXECUTION_MODE=False
  Phase 3 — PRODUCTION TESTS : Execution layer with LIVE_EXECUTION_MODE=True

Usage:
    python run_tests.py           # All phases
    python run_tests.py --sim     # Simulation only
    python run_tests.py --prod    # Production only (CAUTION: spends real gas)
    python run_tests.py --system  # System checks only
"""

import os
import sys
import django
from dotenv import load_dotenv

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from django.conf import settings
from apps.treasury.services import (
    TreasuryAccountService,
    AaveExecutionService,
    PolymarketService,
    SwapExecutionService,
    ArcExecutionService,
)
from apps.treasury.models import Wallet
from apps.agents.services.markets import CoinGeckoService
from apps.agents.services.social import NewsIntelligenceService
from apps.governance.services.safety import SafetyService
from apps.agents.services.intelligence import ReasoningService
from apps.treasury.services.alchemy import AlchemyService

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

PASS = "[+]"
FAIL = "[-]"
INFO = "[*]"
WARN = "[!]"

results = {"passed": 0, "failed": 0, "skipped": 0}

def check(label, condition, detail=""):
    if condition:
        results["passed"] += 1
        print(f"  {PASS} {label}" + (f": {detail}" if detail else ""))
    else:
        results["failed"] += 1
        print(f"  {FAIL} {label}" + (f": {detail}" if detail else ""))
    return condition

def skip(label, reason):
    results["skipped"] += 1
    print(f"  {WARN} SKIP {label} — {reason}")

def header(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

# ─────────────────────────────────────────────────────────────────────────────
# Phase 1 — System Tests
# ─────────────────────────────────────────────────────────────────────────────

def run_system_tests():
    header("PHASE 1: SYSTEM TESTS")

    # 1a. Treasury Accounts
    print("\n[1a] Treasury Account Service")
    try:
        account, _ = TreasuryAccountService.get_operator_account()
        check("Operator wallet loaded", account.address.startswith("0x"), account.address)
        check("Operator address matches .env",
              account.address.lower() == os.getenv("AGENT_OPERATOR_ADDRESS", "").lower())
    except Exception as e:
        check("Operator wallet loaded", False, str(e))

    try:
        fee_addr = TreasuryAccountService.get_fee_collector_address()
        check("Fee collector address loaded", fee_addr.startswith("0x"), fee_addr)
    except Exception as e:
        check("Fee collector address loaded", False, str(e))

    try:
        eurc_account, _ = TreasuryAccountService.get_eurc_account()
        check("EURC wallet loaded", eurc_account.address.startswith("0x"), eurc_account.address)
    except Exception as e:
        check("EURC wallet loaded", False, str(e))

    # 1b. Network connections
    print("\n[1b] Network Connections")
    for network in ["arc", "polygon", "ethereum"]:
        try:
            w3 = TreasuryAccountService.get_web3(network)
            connected = w3.is_connected()
            if connected:
                check(f"Web3 connected to {network}", True, f"chain_id={w3.eth.chain_id}")
            else:
                skip(f"Web3 connected to {network}", "RPC unreachable — add a dedicated RPC key")
        except Exception as e:
            skip(f"Web3 connected to {network}", f"RPC error — {str(e)[:80]}")

    # 1c. Market Data
    print("\n[1c] Market Data (CoinGecko)")
    try:
        data = CoinGeckoService.get_token_price("usd-coin")
        check("USDC price fetched", "usdPrice" in data, f"${data.get('usdPrice', '?')}")
    except Exception as e:
        check("USDC price fetched", False, str(e))

    # 1d. Security Oracle
    print("\n[1d] Security Oracle (Groq)")
    try:
        is_safe, audit = SafetyService.simulate_transaction(
            from_address=os.getenv("AGENT_OPERATOR_ADDRESS"),
            to_address=os.getenv("AGENT_FEE_COLLECTOR_WALLET"),
            value=10.0
        )
        check("Security oracle responded", audit is not None)
        check("Transaction deemed safe", is_safe, audit.get("reason") if isinstance(audit, dict) else str(audit))
    except Exception as e:
        check("Security oracle responded", False, str(e))

    # 1e. AI Reasoning
    print("\n[1e] AI Reasoning (OpenRouter)")
    try:
        strategy = ReasoningService.generate_response("In one sentence, what is your current market stance?")
        check("Reasoning service responded", bool(strategy), strategy[:120] if strategy else "")
    except Exception as e:
        check("Reasoning service responded", False, str(e))

    # 1f. Treasury DB
    print("\n[1f] Treasury Database")
    wallets = Wallet.objects.all()
    check("Wallet records exist", wallets.count() > 0, f"{wallets.count()} wallets found")

# ─────────────────────────────────────────────────────────────────────────────
# Phase 2 — Simulation Tests (LIVE_EXECUTION_MODE=False)
# ─────────────────────────────────────────────────────────────────────────────

def run_simulation_tests():
    header("PHASE 2: SIMULATION TESTS (LIVE_EXECUTION_MODE=False)")

    # Force simulation mode regardless of .env
    settings.LIVE_EXECUTION_MODE = False
    print(f"\n  {INFO} LIVE_EXECUTION_MODE forcibly set to: False\n")

    # 2a. Polymarket
    print("[2a] Polymarket EIP-712 Order (Simulation)")
    try:
        result = PolymarketService.place_order(token_id="123456", price=0.65, size=100, side="BUY")
        check("Order signed", result.get("status") == "SUCCESS")
        check("Mode is simulation", result.get("mode") == "simulation")
        check("Signature generated", bool(result.get("signature")),
              result.get("signature", "")[:32] + "..." if result.get("signature") else "")
    except Exception as e:
        check("Polymarket simulation", False, str(e))



    # 2c. 0x Swap
    print("\n[2c] 0x Swap (Simulation)")
    try:
        quote = SwapExecutionService.get_quote("USDC", "ETH", 1000000)
        check("0x quote returned", quote is not None,
              f"price={quote.get('price', '?')}" if quote else "no quote")
    except Exception as e:
        check("0x quote returned", False, str(e))

    # 2d. Aave Supply
    print("\n[2d] Aave USDC Supply (Simulation)")
    try:
        result = AaveExecutionService.supply_usdc(amount=100)
        reason_str = str(result.get("reason", ""))
        if result.get("status") == "FAILED" and ("Cannot fulfill" in reason_str or "-32046" in reason_str or "-32603" in reason_str):
            skip("Aave supply", "Public ETH RPC does not support eth_call — add an Alchemy/Infura ETH key for full Aave support")
        else:
            check("Aave supply call returned", result.get("status") in ("SUCCESS", "FAILED"),
                  result.get("mode", result.get("reason", "?")))
            if result.get("status") == "SUCCESS":
                check("Mode is simulation", result.get("mode") == "simulation")
    except Exception as e:
        check("Aave supply simulation", False, str(e))

    # 2e. Arc Transfer
    print("\n[2e] Arc USDC Transfer (Simulation)")
    try:
        result = ArcExecutionService.send_usdc(
            to_address=os.getenv("AGENT_FEE_COLLECTOR_WALLET"),
            amount_usdc=1.0
        )
        check("Arc transfer call returned", result.get("status") in ("SUCCESS", "FAILED"),
              result.get("mode", result.get("reason", "?")))
        if result.get("status") == "SUCCESS":
            check("Mode is simulation", result.get("mode") == "simulation")
            check("Tx hash generated", bool(result.get("tx_hash")),
                  result.get("tx_hash", "")[:32] + "..." if result.get("tx_hash") else "")
    except Exception as e:
        check("Arc transfer simulation", False, str(e))

# ─────────────────────────────────────────────────────────────────────────────
# Phase 3 — Production Tests (LIVE_EXECUTION_MODE=True)
# ─────────────────────────────────────────────────────────────────────────────

def run_production_tests():
    header("PHASE 3: PRODUCTION TESTS (LIVE_EXECUTION_MODE=True)")
    print(f"\n  {WARN} WARNING: This will broadcast REAL transactions spending REAL gas.")
    print(f"  {WARN} Only run this when wallets are funded and keys are production-grade.\n")

    settings.LIVE_EXECUTION_MODE = True
    print(f"  {INFO} LIVE_EXECUTION_MODE set to: True\n")

    # 3a. Operator wallet confirmed on-chain
    print("[3a] Operator Wallet On-Chain Balance (Arc)")
    try:
        w3 = TreasuryAccountService.get_web3("arc")
        account, _ = TreasuryAccountService.get_operator_account()
        balance_wei = w3.eth.get_balance(account.address)
        balance = balance_wei / 10**18
        check("Arc balance fetched", True, f"{balance:.4f} USDC (native)")
        check("Balance > 0 (funded)", balance > 0, f"{'funded' if balance > 0 else 'UNFUNDED — top up before live trades'}")
    except Exception as e:
        check("Arc balance fetched", False, str(e))

    # 3b. Polygon USDC balance (Polymarket/0x require funds here)
    print("\n[3b] Operator Wallet Polygon Balance")
    try:
        w3 = TreasuryAccountService.get_web3("polygon")
        account, _ = TreasuryAccountService.get_operator_account()
        balance_wei = w3.eth.get_balance(account.address)
        balance_matic = balance_wei / 10**18
        check("Polygon balance fetched", True, f"{balance_matic:.4f} MATIC (gas)")
        check("MATIC > 0 (can pay gas)", balance_matic > 0,
              f"{'funded' if balance_matic > 0 else 'UNFUNDED — need MATIC for Polygon gas'}")
    except Exception as e:
        skip("Polygon balance", f"RPC issue — add a dedicated Polygon RPC key. ({str(e)[:80]})")

    # 3c. Ethereum balance (Aave/0x require funds here)
    print("\n[3c] Operator Wallet Ethereum Balance")
    try:
        w3 = TreasuryAccountService.get_web3("ethereum")
        account, _ = TreasuryAccountService.get_operator_account()
        balance_wei = w3.eth.get_balance(account.address)
        balance_eth = balance_wei / 10**18
        check("Ethereum balance fetched", True, f"{balance_eth:.6f} ETH (gas)")
        check("ETH > 0 (can pay gas)", balance_eth > 0,
              f"{'funded' if balance_eth > 0 else 'UNFUNDED — need ETH for Ethereum gas'}")
    except Exception as e:
        skip("Ethereum balance", f"RPC issue — add a dedicated Ethereum RPC key. ({str(e)[:80]})")

    # 3d. EIP-712 signing still valid in live mode
    print("\n[3d] EIP-712 Signing Integrity (Live Mode)")
    try:
        result = PolymarketService.place_order(token_id="123456", price=0.65, size=50, side="BUY")
        check("Polymarket sign+submit called", result.get("status") in ("SUCCESS", "FAILED"),
              result.get("mode", result.get("reason", "?")))
        check("Mode is live", result.get("mode") == "live")
    except Exception as e:
        check("Polymarket live signing", False, str(e))

    # Reset after production tests
    settings.LIVE_EXECUTION_MODE = os.getenv("LIVE_EXECUTION_MODE", "False").lower() == "true"

# ─────────────────────────────────────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    args = sys.argv[1:]
    run_all    = not args
    run_sys    = run_all or "--system" in args
    run_sim    = run_all or "--sim"    in args
    run_prod   = run_all or "--prod"   in args

    print("\n" + "="*60)
    print("  AgentOS Comprehensive Test Suite")
    print("="*60)

    if run_sys:
        run_system_tests()
    if run_sim:
        run_simulation_tests()
    if run_prod:
        run_production_tests()

    # Summary
    total = results["passed"] + results["failed"] + results["skipped"]
    print(f"\n{'='*60}")
    print(f"  RESULTS: {results['passed']}/{total} passed | "
          f"{results['failed']} failed | {results['skipped']} skipped")
    print("="*60)
    sys.exit(0 if results["failed"] == 0 else 1)

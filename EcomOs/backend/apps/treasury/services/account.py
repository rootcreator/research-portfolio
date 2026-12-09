import os
import logging
from django.conf import settings
from web3 import Web3
from eth_account import Account

logger = logging.getLogger(__name__)


class TreasuryAccountService:
    """
    Central account authority for the AgentOS Execution Layer.

    The agent has three distinct wallets. All execution services must request
    their signing accounts from this class — never read private keys directly.

    Wallet Roles
    ------------
    OPERATOR      (AGENT_OPERATOR_ADDRESS)        — Main hot wallet. Signs all
                                                    protocol transactions: Polymarket, Aave, 0x, Arc.
                                                    Must hold USDC on each required chain.

    EURC          (AGENT_EURC_WALLET)             — Dedicated EURC operations.
                                                    Used for EURC bridging and
                                                    EURC-denominated yield strategies.

    FEE_COLLECTOR (AGENT_FEE_COLLECTOR_WALLET)    — Receive-only. Collects protocol fees.
                                                    Should NEVER be used to sign sends.

    Protocol → Wallet & Network Routing
    ------------------------------------
    Polymarket   → OPERATOR  (Polygon USDC)
    Aave         → OPERATOR  (Ethereum USDC)
    0x Swap      → OPERATOR  (Ethereum / Polygon)
    Li.Fi Bridge → OPERATOR  (source chain)
    Arc Transfer → OPERATOR  (Arc Testnet USDC)
    EURC Ops     → EURC
    Fee Receive  → FEE_COLLECTOR (read-only, never send)
    """

    # --- Chain configurations ---
    NETWORKS = {
        "arc":      {"rpc_attr": "ALCHEMY_BASE_URL", "chain_id": int(os.getenv("CHAIN_ID_ARC", 5042002))},
        "ethereum": {"rpc_attr": "ETH_RPC_URL",      "chain_id": 1},
        "polygon":  {"rpc_attr": "POLYGON_RPC_URL",  "chain_id": 137},
    }

    # --- Protocol → default network ---
    PROTOCOL_NETWORKS = {
        "polymarket":  "polygon",
        "aave":        "ethereum",
        "0x":          "ethereum",
        "lifi":        "ethereum",
        "arc":         "arc",
    }

    # -------------------------------------------------------------------------
    # Account accessors
    # -------------------------------------------------------------------------

    @classmethod
    def get_operator_account(cls):
        """
        Returns (Account, private_key) for the main OPERATOR wallet.
        Used by: Polymarket, Aave, 0x, Li.Fi, Arc.
        """
        return cls._load_account("AGENT_OPERATOR_PRIVATE_KEY", "OPERATOR")

    @classmethod
    def get_eurc_account(cls):
        """
        Returns (Account, private_key) for the EURC wallet.
        Used by: EURC bridging and EURC yield strategies.
        """
        return cls._load_account("AGENT_EURC_PRIVATE_KEY", "EURC")

    @classmethod
    def get_fee_collector_address(cls) -> str:
        """
        Returns the public address of the fee collector wallet.
        RECEIVE-ONLY — never sign outgoing transactions with this wallet.
        """
        addr = os.getenv("AGENT_FEE_COLLECTOR_WALLET")
        if not addr:
            raise ValueError("AGENT_FEE_COLLECTOR_WALLET is not configured.")
        return addr

    @classmethod
    def _load_account(cls, key_env_var: str, label: str):
        """Internal helper — loads an Account from an env var private key."""
        private_key = os.getenv(key_env_var)
        if not private_key:
            raise ValueError(
                f"{key_env_var} is not configured. "
                f"Set it in your .env file to enable {label} wallet operations."
            )
        return Account.from_key(private_key), private_key

    # -------------------------------------------------------------------------
    # Web3 connections
    # -------------------------------------------------------------------------

    @classmethod
    def get_web3(cls, network: str) -> Web3:
        """
        Returns a connected Web3 instance for the given network.
        Supported: 'arc', 'ethereum', 'polygon'.
        """
        network = network.lower()
        config = cls.NETWORKS.get(network)
        if not config:
            raise ValueError(
                f"Unknown network '{network}'. "
                f"Valid options: {list(cls.NETWORKS.keys())}"
            )
        rpc_url = getattr(settings, config["rpc_attr"], None)
        if not rpc_url:
            raise ValueError(
                f"RPC URL not configured for network '{network}' "
                f"(settings.{config['rpc_attr']})"
            )
        return Web3(Web3.HTTPProvider(rpc_url))

    @classmethod
    def get_web3_for_protocol(cls, protocol: str) -> Web3:
        """
        Convenience: returns the correct Web3 instance for a named protocol.
        e.g. get_web3_for_protocol('polymarket') → Polygon Web3
        """
        network = cls.PROTOCOL_NETWORKS.get(protocol.lower())
        if not network:
            raise ValueError(
                f"No network mapping for protocol '{protocol}'. "
                f"Valid protocols: {list(cls.PROTOCOL_NETWORKS.keys())}"
            )
        return cls.get_web3(network)

    # -------------------------------------------------------------------------
    # Treasury DB integration
    # -------------------------------------------------------------------------

    @classmethod
    def get_operational_wallet(cls):
        """
        Returns (or creates) the DB Wallet record for the OPERATOR wallet.
        Ties every on-chain transaction to the treasury ledger.
        """
        from apps.treasury.models import Wallet
        account, _ = cls.get_operator_account()
        wallet, created = Wallet.objects.get_or_create(
            address=account.address,
            defaults={
                "name": "Agent Operator Wallet",
                "wallet_type": Wallet.WalletType.OPERATIONAL,
                "asset": "USDC",
                "is_active": True,
            },
        )
        if created:
            logger.info(f"TreasuryAccountService: Registered operator wallet {account.address}")
        return wallet

    @classmethod
    def record_transaction(cls, wallet, workflow_task, amount, asset, tx_hash, status, metadata=None):
        """
        Creates a Transaction record in the treasury DB after execution.
        Provides a full audit trail of every agent action.
        """
        from apps.treasury.models import Transaction
        return Transaction.objects.create(
            wallet=wallet,
            workflow_task=workflow_task,
            amount=amount,
            asset=asset,
            status=status,
            tx_hash=tx_hash,
            metadata=metadata or {},
        )

    # -------------------------------------------------------------------------
    # Kill-switch
    # -------------------------------------------------------------------------

    @classmethod
    def is_live(cls) -> bool:
        """
        Returns True only when LIVE_EXECUTION_MODE=True in .env.
        All execution services check this before broadcasting transactions.
        """
        return getattr(settings, "LIVE_EXECUTION_MODE", False)

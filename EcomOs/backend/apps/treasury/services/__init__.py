"""
Treasury Services Package
=========================
All execution services import their signing credentials and Web3 connections
from TreasuryAccountService — the single source of truth for the agent's
operator wallet.

Usage:
    from apps.treasury.services import TreasuryAccountService
    from apps.treasury.services import AaveExecutionService
    from apps.treasury.services import PolymarketService
    from apps.treasury.services import SwapExecutionService, ArcExecutionService
"""

from apps.treasury.services.account import TreasuryAccountService
from apps.treasury.services.aave import AaveExecutionService
from apps.treasury.services.polymarket import PolymarketService
from apps.treasury.services.execution import SwapExecutionService, ArcExecutionService

__all__ = [
    "TreasuryAccountService",
    "AaveExecutionService",
    "PolymarketService",
    "SwapExecutionService",
    "ArcExecutionService",
]

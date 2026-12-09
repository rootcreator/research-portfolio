from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Wallet, Transaction, SpendingPolicy
from .serializers import WalletSerializer, TransactionSerializer, SpendingPolicySerializer
from .services.alchemy import AlchemyService

class WalletViewSet(viewsets.ModelViewSet):
    queryset = Wallet.objects.all()
    serializer_class = WalletSerializer

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Returns aggregate stats across all wallets."""
        from django.db.models import Sum, Count
        stats = self.get_queryset().aggregate(
            total_balance=Sum('balance'),
            wallet_count=Count('id')
        )
        return Response({
            "total_balance": stats['total_balance'] or 0,
            "wallet_count": stats['wallet_count'],
            "currency": "USDC"
        })

    @action(detail=False, methods=['post'])
    def sync_all(self, request):
        """Triggers live on-chain sync for all wallets."""
        wallets = self.get_queryset()
        results = []
        for wallet in wallets:
            from django.conf import settings
            usdc_contract = getattr(settings, 'USDC_CONTRACT_ADDRESS', "0x3600000000000000000000000000000000000000")
            eurc_contract = getattr(settings, 'EURC_CONTRACT_ADDRESS', "0x89B50855Aa3bE2F677cD6303Cec089B5F319D72a")
            contract_address = eurc_contract if wallet.asset == 'EURC' else usdc_contract
            balance = AlchemyService.get_token_balance(wallet.address, contract_address)
            native = AlchemyService.get_balance(wallet.address)
            wallet.balance = balance
            wallet.save()
            results.append({
                "address": wallet.address,
                "asset": wallet.asset,
                "token_balance": balance,
                "native_balance": native,
            })

        return Response({"status": "SUCCESS", "synced_count": len(results), "results": results})

    @action(detail=True, methods=['get'])
    def live_sync(self, request, pk=None):
        """Fetches real-time balances from Arc, Ethereum, and Polygon for a single wallet."""
        from django.conf import settings
        from web3 import Web3

        wallet = self.get_object()

        # 1. Arc USDC/EURC token balance
        usdc_address = getattr(settings, 'USDC_CONTRACT_ADDRESS', "0x3600000000000000000000000000000000000000")
        eurc_address = getattr(settings, 'EURC_CONTRACT_ADDRESS', "0x89B50855Aa3bE2F677cD6303Cec089B5F319D72a")
        token_contract = eurc_address if wallet.asset == 'EURC' else usdc_address
        arc_token_balance = AlchemyService.get_token_balance(wallet.address, token_contract)
        arc_native_balance = AlchemyService.get_balance(wallet.address)

        wallet.balance = arc_token_balance
        wallet.save()

        # 2. Ethereum gas balance
        eth_balance = 0.0
        try:
            eth_w3 = Web3(Web3.HTTPProvider(getattr(settings, 'ETH_RPC_URL', '')))
            if eth_w3.is_connected():
                eth_balance = eth_w3.eth.get_balance(
                    Web3.to_checksum_address(wallet.address)
                ) / 10**18
        except Exception:
            pass

        # 3. Polygon gas balance
        matic_balance = 0.0
        try:
            poly_w3 = Web3(Web3.HTTPProvider(getattr(settings, 'POLYGON_RPC_URL', '')))
            if poly_w3.is_connected():
                matic_balance = poly_w3.eth.get_balance(
                    Web3.to_checksum_address(wallet.address)
                ) / 10**18
        except Exception:
            pass

        return Response({
            "address": wallet.address,
            "asset": wallet.asset,
            "arc_token_balance": arc_token_balance,
            "arc_native_balance": arc_native_balance,
            "eth_gas_balance": round(eth_balance, 8),
            "matic_gas_balance": round(matic_balance, 8),
            "status": "LIVE_SYNC_COMPLETE"
        })

class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Transaction.objects.all().order_by('-created_at')
    serializer_class = TransactionSerializer

class SpendingPolicyViewSet(viewsets.ModelViewSet):
    queryset = SpendingPolicy.objects.all()
    serializer_class = SpendingPolicySerializer

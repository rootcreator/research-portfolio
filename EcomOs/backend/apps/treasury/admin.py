from django.contrib import admin
from .models import Wallet, Transaction, SpendingPolicy

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'wallet_type', 'balance', 'asset', 'is_active')
    list_filter = ('wallet_type', 'is_active', 'asset')
    search_fields = ('name', 'address')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'wallet', 'amount', 'asset', 'status', 'created_at')
    list_filter = ('status', 'asset')
    search_fields = ('wallet__name', 'tx_hash')

@admin.register(SpendingPolicy)
class SpendingPolicyAdmin(admin.ModelAdmin):
    list_display = ('name', 'max_daily_spend', 'max_single_tx', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)

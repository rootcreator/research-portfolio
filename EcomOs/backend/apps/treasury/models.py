from django.db import models
from django.utils.translation import gettext_lazy as _

class Wallet(models.Model):
    class WalletType(models.TextChoices):
        MASTER = 'MASTER', _('Master Treasury')
        OPERATIONAL = 'OPERATIONAL', _('Operational Treasury')
        STRATEGY = 'STRATEGY', _('Strategy Treasury')
        ESCROW = 'ESCROW', _('Escrow Treasury')

    address = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)
    wallet_type = models.CharField(max_length=50, choices=WalletType.choices, default=WalletType.OPERATIONAL)
    balance = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    asset = models.CharField(max_length=50, default='USDC')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.address})"

class Transaction(models.Model):
    class Status(models.TextChoices):
        REQUESTED = 'REQUESTED', _('Requested')
        APPROVED = 'APPROVED', _('Approved')
        EXECUTED = 'EXECUTED', _('Executed')
        FAILED = 'FAILED', _('Failed')

    wallet = models.ForeignKey(Wallet, related_name='transactions', on_delete=models.CASCADE)
    workflow_task = models.ForeignKey('agents.WorkflowTask', on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    asset = models.CharField(max_length=50, default='USDC')
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.REQUESTED)
    tx_hash = models.CharField(max_length=255, null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Tx {self.id}: {self.amount} {self.asset} ({self.status})"

class SpendingPolicy(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    max_daily_spend = models.DecimalField(max_digits=20, decimal_places=8)
    max_single_tx = models.DecimalField(max_digits=20, decimal_places=8)
    allowed_protocols = models.JSONField(default=list, blank=True)
    blocked_protocols = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

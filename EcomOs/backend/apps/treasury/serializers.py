from rest_framework import serializers
from .models import Wallet, Transaction, SpendingPolicy

class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'

class SpendingPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = SpendingPolicy
        fields = '__all__'

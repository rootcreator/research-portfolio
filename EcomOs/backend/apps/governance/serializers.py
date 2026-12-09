from rest_framework import serializers
from .models import Policy, GovernanceEvent

class PolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = Policy
        fields = '__all__'

class GovernanceEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = GovernanceEvent
        fields = '__all__'

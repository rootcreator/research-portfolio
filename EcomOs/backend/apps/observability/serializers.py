from rest_framework import serializers
from .models import ExecutionLog, ReasoningTrace

class ExecutionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExecutionLog
        fields = '__all__'

class ReasoningTraceSerializer(serializers.ModelSerializer):
    agent_name = serializers.SerializerMethodField()
    agent_type = serializers.SerializerMethodField()

    class Meta:
        model = ReasoningTrace
        fields = '__all__'

    def get_agent_name(self, obj):
        return obj.agent.name if obj.agent else "System"

    def get_agent_type(self, obj):
        return obj.agent.type if obj.agent else "SYSTEM"

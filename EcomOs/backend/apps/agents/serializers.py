from rest_framework import serializers
from .models import Agent, Workflow, WorkflowTask
from apps.observability.models import ReasoningTrace, ExecutionLog
from apps.treasury.models import Transaction

class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = '__all__'

class WorkflowTaskSerializer(serializers.ModelSerializer):
    agent_name = serializers.SerializerMethodField()
    agent_type = serializers.SerializerMethodField()

    class Meta:
        model = WorkflowTask
        fields = '__all__'

    def get_agent_name(self, obj):
        return obj.agent.name if obj.agent else "System"

    def get_agent_type(self, obj):
        return obj.agent.type if obj.agent else "ORCHESTRATOR"

class ReasoningTraceSerializer(serializers.ModelSerializer):
    agent_name = serializers.SerializerMethodField()

    class Meta:
        model = ReasoningTrace
        fields = '__all__'

    def get_agent_name(self, obj):
        return obj.agent.name if obj.agent else "System"

class ExecutionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExecutionLog
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'

class WorkflowSerializer(serializers.ModelSerializer):
    tasks = WorkflowTaskSerializer(many=True, read_only=True)
    traces = ReasoningTraceSerializer(many=True, read_only=True)
    logs = ExecutionLogSerializer(many=True, read_only=True)

    class Meta:
        model = Workflow
        fields = '__all__'

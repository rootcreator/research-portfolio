from rest_framework import viewsets, filters
from .models import ExecutionLog, ReasoningTrace
from .serializers import ExecutionLogSerializer, ReasoningTraceSerializer

class ExecutionLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExecutionLog.objects.all().order_by('-created_at')
    serializer_class = ExecutionLogSerializer

class ReasoningTraceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ReasoningTrace.objects.all().order_by('created_at')
    serializer_class = ReasoningTraceSerializer
    filterset_fields = ['workflow_id', 'agent_id']
    
    def get_queryset(self):
        queryset = ReasoningTrace.objects.all().order_by('created_at')
        workflow_id = self.request.query_params.get('workflow_id')
        if workflow_id:
            queryset = queryset.filter(workflow_id=workflow_id)
        return queryset

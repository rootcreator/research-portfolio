from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Agent, Workflow
from .serializers import AgentSerializer, WorkflowSerializer
from core.orchestration.demo_runner import DemoWorkflowRunner

class AgentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer

class WorkflowViewSet(viewsets.ModelViewSet):
    queryset = Workflow.objects.all().order_by('-created_at')
    serializer_class = WorkflowSerializer

    @action(detail=False, methods=['post'], url_path='run-demo')
    def run_demo(self, request):
        objective = request.data.get('objective')
        simulation_only = request.data.get('simulation_only', False)
        
        if not objective:
            return Response({"error": "Objective is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            workflow = DemoWorkflowRunner.run_investment_demo(objective, simulation_only=simulation_only)
            serializer = self.get_serializer(workflow)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

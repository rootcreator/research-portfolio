from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Policy, GovernanceEvent, SystemGovernanceState
from .serializers import PolicySerializer, GovernanceEventSerializer

class GovernanceViewSet(viewsets.ViewSet):
    @action(detail=False, methods=['get'])
    def system_state(self, request):
        from apps.treasury.services.account import TreasuryAccountService
        state = SystemGovernanceState.get_state()
        return Response({
            "is_paused": state.is_paused,
            "reason": state.reason,
            "updated_at": state.updated_at,
            "live_execution_mode": TreasuryAccountService.is_live()
        })

    @action(detail=False, methods=['post'])
    def toggle_pause(self, request):
        state = SystemGovernanceState.get_state()
        state.is_paused = not state.is_paused
        state.reason = request.data.get('reason', 'Manual override by Administrator')
        state.save()
        
        # Log the event
        GovernanceEvent.objects.create(
            event_type=GovernanceEvent.EventType.SYSTEM_PAUSE if state.is_paused else GovernanceEvent.EventType.EMERGENCY_RESUME,
            severity=GovernanceEvent.Severity.CRITICAL,
            payload={"reason": state.reason}
        )
        
        return Response({
            "is_paused": state.is_paused,
            "reason": state.reason
        })

class PolicyViewSet(viewsets.ModelViewSet):
    queryset = Policy.objects.all()
    serializer_class = PolicySerializer

class GovernanceEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = GovernanceEvent.objects.all().order_by('-created_at')
    serializer_class = GovernanceEventSerializer

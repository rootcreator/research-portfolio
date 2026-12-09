from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.agents.views import AgentViewSet, WorkflowViewSet
from apps.treasury.views import WalletViewSet, TransactionViewSet, SpendingPolicyViewSet
from apps.governance.views import PolicyViewSet, GovernanceEventViewSet, GovernanceViewSet
from apps.memory.views import MemoryEmbeddingViewSet
from apps.observability.views import ReasoningTraceViewSet, ExecutionLogViewSet

router = DefaultRouter()
router.register(r'agents', AgentViewSet)
router.register(r'workflows', WorkflowViewSet)
router.register(r'wallets', WalletViewSet)
router.register(r'transactions', TransactionViewSet)
router.register(r'spending-policies', SpendingPolicyViewSet)
router.register(r'policies', PolicyViewSet)
router.register(r'governance-events', GovernanceEventViewSet)
router.register(r'governance-core', GovernanceViewSet, basename='governance-core')
router.register(r'memories', MemoryEmbeddingViewSet)
router.register(r'traces', ReasoningTraceViewSet)
router.register(r'execution-logs', ExecutionLogViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
]

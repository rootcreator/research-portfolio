import logging
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from apps.treasury.models import Transaction
from apps.governance.models import GovernanceEvent

logger = logging.getLogger(__name__)

class AnomalyDetectionService:
    @staticmethod
    def inspect_agent_activity(agent_id):
        """
        Analyzes recent activity for a specific agent to detect anomalies based on centralized thresholds.
        """
        now = timezone.now()
        one_hour_ago = now - timedelta(hours=1)
        
        # 1. Check transaction frequency
        recent_txs = Transaction.objects.filter(
            workflow_task__agent_id=agent_id,
            created_at__gte=one_hour_ago
        )
        
        tx_count = recent_txs.count()
        if tx_count > settings.ANOMALY_TX_FREQUENCY_LIMIT:
            AnomalyDetectionService.trigger_anomaly_alert(
                agent_id, 
                "HIGH_FREQUENCY_TX", 
                f"Agent performed {tx_count} transactions (Limit: {settings.ANOMALY_TX_FREQUENCY_LIMIT}/hr)."
            )
            return True

        # 2. Check for sudden spikes in volume
        total_volume = sum(tx.amount for tx in recent_txs)
        if total_volume > settings.ANOMALY_VOLUME_LIMIT_USDC:
            AnomalyDetectionService.trigger_anomaly_alert(
                agent_id, 
                "VOLUME_SPIKE", 
                f"Agent moved {total_volume} USDC (Limit: {settings.ANOMALY_VOLUME_LIMIT_USDC}/hr)."
            )
            return True

        return False

    @staticmethod
    def trigger_anomaly_alert(agent_id, anomaly_type, message):
        """
        Logs a critical governance event and initiates safety protocols.
        """
        logger.error(f"ANOMALY DETECTED [{anomaly_type}] for Agent {agent_id}: {message}")
        
        GovernanceEvent.objects.create(
            event_type=GovernanceEvent.EventType.ANOMALY_DETECTED,
            severity=GovernanceEvent.Severity.CRITICAL,
            payload={
                "agent_id": agent_id,
                "anomaly_type": anomaly_type,
                "message": message
            }
        )
        
        # In a real system, this would trigger an 'Emergency Pause' via the Event Bus
        # EventBus.publish(EventTypes.EMERGENCY_STOP, {"agent_id": agent_id})

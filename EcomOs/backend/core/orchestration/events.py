import json
import logging
from django.utils import timezone
from apps.observability.models import ExecutionLog

logger = logging.getLogger(__name__)

class EventBus:
    @staticmethod
    def emit(event_type, workflow_id=None, payload=None):
        """
        Emits a system-wide event.
        In production, this would go to Redis Streams or NATS.
        For MVP, we log it and store it in ExecutionLogs.
        """
        event = {
            "event_type": event_type,
            "workflow_id": workflow_id,
            "timestamp": timezone.now().isoformat(),
            "payload": payload or {}
        }
        
        # Log to standard output/file
        logger.info(f"EVENT: {json.dumps(event)}")
        
        # Store in observability layer
        ExecutionLog.objects.create(
            workflow_id=workflow_id,
            service='EventBus',
            message=f"Event Emitted: {event_type}",
            metadata=event
        )
        
        return event

# Constants for Event Types as per Blueprint
class EventTypes:
    # Workflow Events
    WORKFLOW_CREATED = "WORKFLOW_CREATED"
    WORKFLOW_STARTED = "WORKFLOW_STARTED"
    WORKFLOW_COMPLETED = "WORKFLOW_COMPLETED"
    WORKFLOW_FAILED = "WORKFLOW_FAILED"
    
    # Agent Events
    AGENT_ASSIGNED = "AGENT_ASSIGNED"
    AGENT_COMPLETED = "AGENT_COMPLETED"
    AGENT_FAILED = "AGENT_FAILED"
    
    # Treasury Events
    TRANSFER_REQUESTED = "TRANSFER_REQUESTED"
    TRANSFER_APPROVED = "TRANSFER_APPROVED"
    TRANSFER_EXECUTED = "TRANSFER_EXECUTED"
    
    # Governance Events
    POLICY_VIOLATION = "POLICY_VIOLATION"
    SYSTEM_PAUSED = "SYSTEM_PAUSED"
    ROLLBACK_TRIGGERED = "ROLLBACK_TRIGGERED"

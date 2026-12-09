import logging
from django.utils import timezone
from apps.agents.models import Workflow, WorkflowTask
from apps.observability.models import ExecutionLog

logger = logging.getLogger(__name__)

class WorkflowEngine:
    @staticmethod
    def transition_to(workflow, new_status):
        """
        Safe state transition for workflows.
        """
        old_status = workflow.status
        workflow.status = new_status
        
        if new_status == Workflow.Status.RUNNING and old_status == Workflow.Status.CREATED:
            workflow.started_at = timezone.now()
        elif new_status in [Workflow.Status.COMPLETED, Workflow.Status.FAILED, Workflow.Status.KILLED]:
            workflow.completed_at = timezone.now()
            
        workflow.save()
        
        ExecutionLog.objects.create(
            workflow=workflow,
            service='WorkflowEngine',
            message=f"Workflow transitioned from {old_status} to {new_status}",
            metadata={'old_status': old_status, 'new_status': new_status}
        )
        
        # TODO: Emit STATE_TRANSITION event
        return workflow

    @staticmethod
    def complete_task(task, output_payload=None, status=WorkflowTask.Status.COMPLETED):
        """
        Marks a task as completed and updates workflow state if necessary.
        """
        task.status = status
        task.output_payload = output_payload or {}
        task.save()
        
        ExecutionLog.objects.create(
            workflow=task.workflow,
            service='WorkflowEngine',
            message=f"Task {task.id} marked as {status}",
            metadata={'task_id': task.id, 'status': status}
        )
        
        # Check if all tasks in the current workflow are done (simple sequence logic for MVP)
        # In a real DAG engine, this would trigger the next nodes
        return task

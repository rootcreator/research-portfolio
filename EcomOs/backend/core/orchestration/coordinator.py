import logging
from django.utils import timezone
from apps.agents.models import Agent, Workflow, WorkflowTask
from apps.observability.models import ExecutionLog

logger = logging.getLogger(__name__)

class RuntimeCoordinator:
    @staticmethod
    def create_workflow(objective, priority='MEDIUM', created_by=None):
        """
        Creates workflow instance and persists initial state.
        """
        workflow = Workflow.objects.create(
            objective=objective,
            priority=priority,
            created_by=created_by,
            status=Workflow.Status.CREATED
        )
        
        ExecutionLog.objects.create(
            workflow=workflow,
            service='RuntimeCoordinator',
            message=f"Workflow created: {workflow.id}",
            metadata={'objective': objective, 'priority': priority}
        )
        
        # TODO: Emit WORKFLOW_CREATED event
        return workflow

    @staticmethod
    def assign_task(workflow, agent_type, input_payload=None):
        """
        Assigns a task to an available agent of the specified type.
        """
        agent = Agent.objects.filter(type=agent_type, status=Agent.Status.ACTIVE).first()
        
        if not agent:
            logger.error(f"No active agent found for type: {agent_type}")
            return None
            
        task = WorkflowTask.objects.create(
            workflow=workflow,
            agent=agent,
            status=WorkflowTask.Status.PENDING,
            input_payload=input_payload or {}
        )
        
        ExecutionLog.objects.create(
            workflow=workflow,
            service='RuntimeCoordinator',
            message=f"Task {task.id} assigned to agent {agent.name}",
            metadata={'agent_id': agent.id, 'task_id': task.id}
        )
        
        # TODO: Dispatch event to queue
        return task

    @staticmethod
    def monitor_workflow(workflow_id):
        """
        Tracks workflow status and metrics.
        """
        try:
            workflow = Workflow.objects.get(id=workflow_id)
            return {
                'id': workflow.id,
                'status': workflow.status,
                'priority': workflow.priority,
                'task_count': workflow.tasks.count(),
                'completed_tasks': workflow.tasks.filter(status='COMPLETED').count(),
                'uptime': (timezone.now() - workflow.created_at).total_seconds()
            }
        except Workflow.DoesNotExist:
            return None

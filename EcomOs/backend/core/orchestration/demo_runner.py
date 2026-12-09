import logging
from .coordinator import RuntimeCoordinator
from .engine import WorkflowEngine
from .events import EventBus, EventTypes
from apps.agents.models import Agent, Workflow, WorkflowTask
from apps.agents.roles.planner import PlannerAgentService
from apps.agents.roles.research import ResearchAgentService
from apps.agents.roles.risk import RiskAgentService
from apps.agents.roles.execution import ExecutionAgentService

logger = logging.getLogger(__name__)

class DemoWorkflowRunner:
    @staticmethod
    def run_investment_demo(objective, simulation_only=False):
        """
        Runs the full 'Network of Agents' demo workflow.
        """
        # 1. Create Workflow
        workflow = RuntimeCoordinator.create_workflow(objective)
        WorkflowEngine.transition_to(workflow, Workflow.Status.RUNNING)
        EventBus.emit(EventTypes.WORKFLOW_STARTED, workflow.id)

        # 2. Planning Phase
        planner_model = Agent.objects.get(type=Agent.AgentType.PLANNER)
        planner = PlannerAgentService(planner_model)
        
        planning_task = RuntimeCoordinator.assign_task(workflow, Agent.AgentType.PLANNER)
        tasks_to_create = planner.run(planning_task)
        WorkflowEngine.complete_task(planning_task, {"tasks": tasks_to_create})

        # 3. Execution of Decomposed Tasks
        logger.info(f"Decomposed objective into {len(tasks_to_create)} tasks.")
        
        for task_def in tasks_to_create:
            agent_type = task_def['type']
            task_input = task_def['input']
            
            logger.info(f"Executing task phase: {agent_type}")
            
            # Inject simulation flag if active
            if simulation_only:
                task_input['simulation_mode'] = True
            
            # Transition to executing specific phase
            try:
                if agent_type == 'RESEARCH':
                    agent_model = Agent.objects.get(type=Agent.AgentType.RESEARCH)
                    agent_service = ResearchAgentService(agent_model)
                elif agent_type == 'RISK':
                    agent_model = Agent.objects.get(type=Agent.AgentType.RISK)
                    agent_service = RiskAgentService(agent_model)
                elif agent_type == 'EXECUTION':
                    agent_model = Agent.objects.get(type=Agent.AgentType.EXECUTION)
                    agent_service = ExecutionAgentService(agent_model)
                else:
                    logger.warning(f"Unknown agent type in task definition: {agent_type}")
                    continue
            except Agent.DoesNotExist:
                logger.error(f"Required agent of type {agent_type} is missing from database.")
                raise Exception(f"Configuration Error: {agent_type} agent not found. Please run seed script.")

            task = RuntimeCoordinator.assign_task(workflow, agent_type, task_input)
            if not task:
                logger.error(f"Failed to assign task for agent type: {agent_type}")
                raise Exception(f"Orchestration Error: Could not assign {agent_type} task.")

            try:
                result = agent_service.run(task)
                WorkflowEngine.complete_task(task, result)
            except Exception as e:
                logger.error(f"Error during agent execution ({agent_type}): {str(e)}")
                WorkflowEngine.complete_task(task, {"error": str(e)}, status=WorkflowTask.Status.FAILED)
                raise e

        # 4. Finalize Workflow
        WorkflowEngine.transition_to(workflow, Workflow.Status.COMPLETED)
        EventBus.emit(EventTypes.WORKFLOW_COMPLETED, workflow.id)
        
        return workflow
        
        return workflow

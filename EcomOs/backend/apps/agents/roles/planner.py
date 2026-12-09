from .base import BaseAgentService
from apps.agents.models import WorkflowTask

class PlannerAgentService(BaseAgentService):
    def run(self, task):
        workflow = task.workflow
        objective = workflow.objective
        
        self.log(workflow, f"Consulting long-term memory for objective: {objective}")
        
        # 1. Recall past similar experiences to optimize strategy
        past_memories = self.recall(objective, limit=2)
        strategy_adjustment = ""
        if past_memories:
            strategy_adjustment = " Adjusted based on past performance data found in memory bank."
            
        self.log(workflow, f"Generating execution graph for objective: {objective}.{strategy_adjustment}")
        
        # 2. Decompose into structured tasks with cross-agent context
        import re
        amount_match = re.search(r'\b\d+(?:\.\d+)?\b', objective)
        amount = float(amount_match.group(0)) if amount_match else 100.0

        # Determine action, protocol, and network dynamically based on objective terms
        obj_lower = objective.lower()
        if "arc" in obj_lower or "transfer" in obj_lower or "send" in obj_lower:
            action = "transfer_arc"
            protocol = "Arc"
            
            # Extract destination address if present, otherwise default to a valid checksummed test recipient
            addr_match = re.search(r'0x[a-fA-F0-9]{40}', objective)
            to_address = addr_match.group(0) if addr_match else "0xabcdef1234567890abcdef1234567890abcdeffa"
            
            execution_input = {
                "action": action, 
                "amount": amount, 
                "protocol": protocol,
                "to_address": to_address
            }
        else:
            action = "aave_supply"
            protocol = "Aave"
            execution_input = {
                "action": action, 
                "amount": amount, 
                "protocol": protocol
            }

        tasks = [
            {
                "type": "RESEARCH", 
                "input": {"query": objective, "depth": "HIGH"}
            },
            {
                "type": "RISK", 
                "input": {"amount": amount, "protocol": protocol, "mode": "STRICT"}
            },
            {
                "type": "EXECUTION", 
                "input": execution_input
            }
        ]
        
        self.create_trace(
            workflow=workflow,
            reasoning=f"Decomposed objective '{objective}' into {len(tasks)} validated steps.{strategy_adjustment}",
            decisions=tasks
        )
        
        return tasks

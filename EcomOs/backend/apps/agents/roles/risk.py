from .base import BaseAgentService
from apps.treasury.models import SpendingPolicy
from apps.governance.models import GovernanceEvent

class RiskAgentService(BaseAgentService):
    def run(self, task):
        workflow = task.workflow
        amount = task.input_payload.get('amount', 0)
        protocol = task.input_payload.get('protocol', 'Unknown')
        
        self.log(workflow, f"Performing live risk assessment for {amount} USDC on {protocol}")
        
        # 1. Fetch active spending policies
        policy = SpendingPolicy.objects.filter(is_active=True).first()
        
        risk_evaluation = {
            "risk_score": 0.0,
            "status": "APPROVED",
            "violations": []
        }
        
        if policy:
            # Check single transaction limit
            if amount > policy.max_single_tx:
                risk_evaluation["status"] = "REJECTED"
                risk_evaluation["violations"].append(f"Amount {amount} exceeds max single tx limit of {policy.max_single_tx}")
            
            # Check protocol whitelist
            if protocol not in policy.allowed_protocols and policy.allowed_protocols:
                risk_evaluation["status"] = "REJECTED"
                risk_evaluation["violations"].append(f"Protocol {protocol} is not in the whitelist")
        
        # 2. Log Governance Event if rejected
        if risk_evaluation["status"] == "REJECTED":
            GovernanceEvent.objects.create(
                event_type=GovernanceEvent.EventType.POLICY_VIOLATION,
                workflow=workflow,
                severity=GovernanceEvent.Severity.HIGH,
                payload={"violations": risk_evaluation["violations"]}
            )
            self.log(workflow, f"RISK REJECTED: {', '.join(risk_evaluation['violations'])}", level='ERROR')
        else:
            self.log(workflow, "Risk assessment passed.")

        self.create_trace(
            workflow=workflow,
            reasoning=f"Validated transaction against active SpendingPolicy '{policy.name if policy else 'Default'}'. Result: {risk_evaluation['status']}",
            confidence=1.0,
            input_context={"amount": amount, "protocol": protocol},
            decisions=[risk_evaluation]
        )
        
        return risk_evaluation

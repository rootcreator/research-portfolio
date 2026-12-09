from .base import BaseAgentService
from apps.treasury.services.execution import SwapExecutionService, ArcExecutionService
from apps.treasury.services.aave import AaveExecutionService
from apps.governance.services.safety import SafetyService
from apps.governance.models import SystemGovernanceState, GovernanceEvent
from apps.governance.services.anomaly_detector import AnomalyDetectionService

class ExecutionAgentService(BaseAgentService):
    def run(self, task):
        workflow = task.workflow
        agent_id = self.agent_model.id
        
        # 0. Global Circuit Breaker Check
        gov_state = SystemGovernanceState.get_state()
        if gov_state.is_paused:
            self.log(workflow, "CRITICAL: System is PAUSED. Action REJECTED.", level="ERROR")
            return {"status": "REJECTED", "reason": "System is in Emergency Pause mode."}

        # 1 & 2. Pre-execution Safety & Transaction Simulation (Groq Oracle)
        dest_address = task.input_payload.get('destination_address', task.input_payload.get('to_address', '0x...'))
        value = task.input_payload.get('amount', 0)
        source_address = task.input_payload.get('source_address', 'Agent')
        is_malicious = task.input_payload.get('is_malicious_test', False)
        
        is_safe, audit = SafetyService.simulate_transaction(
            from_address=source_address,
            to_address=dest_address,
            value=value,
            is_malicious_test=is_malicious
        )
        
        if not is_safe:
            reason = audit.get('reason', 'Unknown risk') if isinstance(audit, dict) else str(audit)
            self.log(workflow, f"SECURITY ALERT: Groq Safety Oracle blocked transaction. Reason: {reason}", level="CRITICAL")
            return {"status": "BLOCKED", "reason": f"Safety Oracle Rejection: {reason}"}

        # 3. Simulation Mode Check
        if task.input_payload.get('simulation_mode', False):
            self.log(workflow, "Simulation Mode: Skipping real contract call/transfer.")
            return {
                "status": "SIMULATION_SUCCESS",
                "tx_hash": "0xsimulation_tx_hash_12345",
                "reason": "Transaction simulation completed successfully."
            }

        # 4. Execution
        action = task.input_payload.get('action', 'transfer')

        if action == 'swap':
            result = SwapExecutionService.get_quote(
                task.input_payload['sell_token'],
                task.input_payload['buy_token'],
                task.input_payload['amount']
            )
        elif action == 'transfer_arc':
            result = ArcExecutionService.send_usdc(
                task.input_payload['to_address'],
                task.input_payload['amount']
            )
        elif action == 'aave_supply':
            result = AaveExecutionService.supply_usdc(
                task.input_payload['amount']
            )
        elif action == 'aave_withdraw':
            result = AaveExecutionService.withdraw_usdc(
                task.input_payload['amount']
            )
        else:
            # Fallback to standard transfer logic
            result = {"status": "SUCCESS", "type": "standard_transfer", "tx_hash": "mock_tx_hash"}
            
        self.log(workflow, f"Execution Complete: {result['status']}")
        
        # Log Governance Event for the action
        GovernanceEvent.objects.create(
            event_type=GovernanceEvent.EventType.POLICY_VIOLATION if result['status'] == 'BLOCKED' else GovernanceEvent.EventType.ACTION_EXECUTED,
            severity=GovernanceEvent.Severity.LOW,
            payload={"action": action, "result": result}
        )
        
        return result

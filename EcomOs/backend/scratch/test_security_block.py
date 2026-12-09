import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import django
from dotenv import load_dotenv

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from apps.agents.models import Agent, WorkflowTask, Workflow
from apps.agents.roles.execution import ExecutionAgentService

def test_security_blocking():
    print("--- Security Blocking Test (Phase 1) ---")
    
    # 1. Get the Execution Agent
    agent_model = Agent.objects.get(type=Agent.AgentType.EXECUTION)
    service = ExecutionAgentService(agent_model)
    
    # 2. Create a Dummy Workflow for logging
    workflow = Workflow.objects.create(objective="Security Test Workflow")
    
    # 3. Case A: High-Risk Destination (Simulated)
    print("\n[TEST A] Attempting transaction with 'is_malicious_test=True'...")
    task_malicious = WorkflowTask.objects.create(
        workflow=workflow,
        input_payload={
            "action": "transfer_arc",
            "to_address": "0x690B9A9E9aa1C9dB991C7721a92d351Db4FaC990", 
            "amount": 0.1,
            "is_malicious_test": True
        }
    )
    
    result_a = service.run(task_malicious)
    print(f"Result: {result_a['status']}")
    if result_a['status'] == 'BLOCKED':
        print("[OK SUCCESS] Security agent successfully BLOCKED the malicious transaction.")
    else:
        print("[FAIL] Security agent FAILED to block the malicious transaction.")

    # 4. Case B: Healthy Transaction
    print("\n[TEST B] Attempting a healthy transaction (Simulation Mode)...")
    task_healthy = WorkflowTask.objects.create(
        workflow=workflow,
        input_payload={
            "action": "transfer_arc",
            "to_address": "0xabcdef1234567890abcdef1234567890abcdef",
            "amount": 0.1,
            "simulation_mode": True 
        }
    )
    
    result_b = service.run(task_healthy)
    print(f"Result: {result_b['status']}")
    if result_b['status'] == 'SIMULATION_SUCCESS':
        print("[OK SUCCESS] Security agent ALLOWED the healthy transaction.")
    else:
        print(f"[FAIL] Security agent blocked a healthy transaction: {result_b.get('reason')}")

if __name__ == "__main__":
    test_security_blocking()

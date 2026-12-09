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

def test_autonomous_execution():
    print("--- Autonomous Execution Test (Arc Testnet) ---")
    
    # 1. Get the Execution Agent from database
    try:
        agent_model = Agent.objects.get(type=Agent.AgentType.EXECUTION)
        print(f"[+] Found Agent: {agent_model.name}")
    except Agent.DoesNotExist:
        print("[-] Error: Trade Executor agent not found in database. Run init_agents.py first.")
        return

    # 2. Initialize the Service
    service = ExecutionAgentService(agent_model)
    
    # 3. Create a Mock Task
    # Sending 0.1 USDC as a test
    destination = "0xabcdef1234567890abcdef1234567890abcdeffa"
    amount = 0.1
    
    print(f"[*] Preparing autonomous transfer of {amount} USDC to {destination}...")
    
    # Create a Dummy Workflow for logging
    workflow = Workflow.objects.create(objective="Execution Test Workflow")
    
    # In a real workflow, the 'Planner' agent would generate this payload
    task = WorkflowTask.objects.create(
        workflow=workflow,
        input_payload={
            "action": "transfer_arc",
            "to_address": destination,
            "amount": amount
        }
    )
    
    # 4. RUN THE AGENT
    print("[!] AGENT STARTING EXECUTION...")
    result = service.run(task)
    
    print("\n--- Execution Result ---")
    if result['status'] == 'SUCCESS':
        print(f"[SUCCESS] Transaction Sent!")
        print(f"[*] Hash: {result['tx_hash']}")
        print(f"[*] Explorer: {result.get('explorer_url', 'N/A (Simulation Mode)')}")
    else:
        print(f"[FAILED] Agent could not execute: {result.get('reason')}")

if __name__ == "__main__":
    # WARNING: This will actually move 0.1 USDC on the Arc Testnet
    confirm = input("Confirm: Run autonomous transfer of 0.1 USDC? (y/n): ")
    if confirm.lower() == 'y':
        test_autonomous_execution()
    else:
        print("Test cancelled.")

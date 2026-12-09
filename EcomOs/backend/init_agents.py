import os
import django
from dotenv import load_dotenv

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
load_dotenv()
django.setup()

from apps.agents.models import Agent

# Get generated agent operator address
agent_address = os.getenv('AGENT_OPERATOR_ADDRESS')

agents = [
    {'name': 'Core Planner', 'type': Agent.AgentType.PLANNER},
    {'name': 'Market Researcher', 'type': Agent.AgentType.RESEARCH},
    {'name': 'Risk Validator', 'type': Agent.AgentType.RISK},
    {'name': 'Trade Executor', 'type': Agent.AgentType.EXECUTION, 'wallet_id': agent_address},
    {'name': 'Health Monitor', 'type': Agent.AgentType.MONITORING},
    {'name': 'Policy Enforcer', 'type': Agent.AgentType.GOVERNANCE},
]

print("Initializing agents for EcomOs...")
for agent_data in agents:
    agent, created = Agent.objects.get_or_create(
        name=agent_data['name'],
        type=agent_data['type'],
        defaults={
            'status': Agent.Status.ACTIVE,
            'wallet_id': agent_data.get('wallet_id')
        }
    )
    if created:
        print(f"Created agent: {agent.name}")
    else:
        # Update existing agent metadata
        if 'wallet_id' in agent_data:
            agent.wallet_id = agent_data['wallet_id']
            agent.save()
        print(f"Verified agent: {agent.name}")

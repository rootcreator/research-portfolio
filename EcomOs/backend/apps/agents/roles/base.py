import abc
from apps.observability.models import ReasoningTrace, ExecutionLog
from apps.memory.service import VectorMemoryService
from apps.memory.models import MemoryEmbedding
from core.orchestration.events import EventBus, EventTypes
from apps.agents.services.openrouter import OpenRouterService

class BaseAgentService(abc.ABC):
    def __init__(self, agent_model):
        self.agent_model = agent_model

    def think(self, prompt, model=None, system_context=None):
        """
        Uses OpenRouter to perform autonomous reasoning.
        """
        messages = []
        if system_context:
            messages.append({"role": "system", "content": system_context})
        else:
            messages.append({"role": "system", "content": f"You are the {self.agent_model.name}, a specialized agent in AgentOS."})
            
        messages.append({"role": "user", "content": prompt})
        
        response = OpenRouterService.chat_completion(messages, model=model)
        if response and 'choices' in response:
            return response['choices'][0]['message']['content']
        return "Reasoning failed. Falling back to deterministic logic."

    def remember(self, content, memory_type=MemoryEmbedding.MemoryType.SEMANTIC, metadata=None):
        """Stores a fact or experience in long-term memory."""
        return VectorMemoryService.store_memory(
            content=content,
            memory_type=memory_type,
            agent=self.agent_model,
            metadata=metadata
        )

    def recall(self, query, limit=5):
        """Retrieves relevant memories based on semantic similarity."""
        return VectorMemoryService.search_similar(
            query_text=query,
            limit=limit,
            agent=self.agent_model
        )

    @abc.abstractmethod
    def run(self, task):
        pass

    def create_trace(self, workflow, reasoning, confidence=1.0, input_context=None, decisions=None):
        """
        Creates a verifiable reasoning trace for an agent action.
        """
        trace = ReasoningTrace.objects.create(
            workflow=workflow,
            agent=self.agent_model,
            reasoning=reasoning,
            confidence=confidence,
            input_context=input_context or {},
            decisions=decisions or []
        )
        
        # In a real system, we would hash this trace and anchor it
        trace.trace_hash = hash(reasoning + str(workflow.id)) # Simple mock hash
        trace.save()
        
        return trace

    def log(self, workflow, message, level='INFO', metadata=None):
        ExecutionLog.objects.create(
            workflow=workflow,
            service=f"Agent:{self.agent_model.name}",
            log_level=level,
            message=message,
            metadata=metadata or {}
        )

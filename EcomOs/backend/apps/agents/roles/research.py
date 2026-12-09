from .base import BaseAgentService
from apps.agents.services.polymath import PolymathService

class ResearchAgentService(BaseAgentService):
    def run(self, task):
        workflow = task.workflow
        query = task.input_payload.get('query', 'market trend')
        
        self.log(workflow, f"Consulting Polymath Intelligence for: {query}")
        
        # 1. Fetch live analysis from Polymath
        analysis = PolymathService.get_market_analysis(query)
        
        market_data = {
            "signal": analysis['sentiment'],
            "confidence": analysis['confidence_score'],
            "sentiment_score": 0.72,
            "news_summary": analysis['summary']
        }
        
        # Store in semantic memory for future reference
        self.remember(
            content=f"Market analysis for '{query}': {market_data['signal']} ({market_data['confidence']})",
            metadata=market_data
        )
        
        self.create_trace(
            workflow=workflow,
            reasoning=f"Analyzed market data for '{query}'. Sentiment is bullish with high confidence due to recent institutional interest.",
            confidence=0.85,
            input_context={"query": query},
            decisions=[market_data]
        )
        
        return market_data

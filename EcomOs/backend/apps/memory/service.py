import requests
import random
import math
import logging
from django.conf import settings
from .models import MemoryEmbedding, VectorField

try:
    from pgvector.django import L2Distance, CosineDistance
except ImportError:
    L2Distance = CosineDistance = None

logger = logging.getLogger(__name__)

class VectorMemoryService:
    @staticmethod
    def generate_embedding(text):
        """
        Generates a live semantic embedding using the Hugging Face Inference API.
        Falls back to a deterministic mock if the API call fails or token is missing.
        """
        token = settings.HUGGINGFACE_API_TOKEN
        model_id = settings.MEMORY_MODEL_ID
        api_url = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{model_id}"
        
        if token != 'hf_token_placeholder':
            try:
                headers = {"Authorization": f"Bearer {token}"}
                response = requests.post(
                    api_url, 
                    headers=headers, 
                    json={"inputs": [text], "options": {"wait_for_model": True}}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    # Handle both single list and nested list responses
                    if isinstance(data, list):
                        embedding = data[0] if isinstance(data[0], list) else data
                        return embedding
                    else:
                        logger.warning(f"Unexpected HF response format: {data}. Falling back to mock.")
                else:
                    logger.warning(f"HF API Error ({response.status_code}): {response.text}. Falling back to mock.")
            except Exception as e:
                logger.warning(f"HF Connection Failed: {str(e)}. Falling back to mock.")
        
        # Deterministic Mock Fallback (for development)
        dims = settings.MEMORY_VECTOR_DIMENSIONS
        random.seed(text)
        embedding = [random.uniform(-1, 1) for _ in range(dims)]
        norm = math.sqrt(sum(x*x for x in embedding))
        return [x/norm for x in embedding]

    @staticmethod
    def store_memory(content, memory_type=MemoryEmbedding.MemoryType.SEMANTIC, agent=None, metadata=None):
        """
        Stores a new memory with its live semantic embedding.
        """
        embedding = VectorMemoryService.generate_embedding(content)
        
        memory = MemoryEmbedding.objects.create(
            agent=agent,
            memory_type=memory_type,
            content=content,
            embedding=embedding,
            metadata=metadata or {}
        )
        
        logger.info(f"Stored {memory_type} memory for agent {agent.name if agent else 'Global'}")
        return memory

    @staticmethod
    def search_similar(query_text, limit=None, agent=None):
        """
        Performs a semantic similarity search using live embeddings.
        """
        search_limit = limit or settings.MEMORY_SEARCH_LIMIT
        query_vector = VectorMemoryService.generate_embedding(query_text)
        
        if VectorField and CosineDistance:
            # Native pgvector search
            queryset = MemoryEmbedding.objects.all()
            if agent:
                queryset = queryset.filter(agent=agent)
            
            return queryset.order_by(CosineDistance('embedding', query_vector))[:search_limit]
        
        # Fallback search for SQLite/Development
        memories = MemoryEmbedding.objects.all()
        if agent:
            memories = memories.filter(agent=agent)
            
        results = []
        for mem in memories:
            if not mem.embedding:
                continue
                
            # Cosine similarity calculation
            similarity = sum(a*b for a, b in zip(query_vector, mem.embedding))
            results.append((mem, similarity))
            
        results.sort(key=lambda x: x[1], reverse=True)
        return [r[0] for r in results[:search_limit]]

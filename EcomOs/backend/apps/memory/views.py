from rest_framework import viewsets
from .models import MemoryEmbedding
from .serializers import MemoryEmbeddingSerializer

class MemoryEmbeddingViewSet(viewsets.ModelViewSet):
    queryset = MemoryEmbedding.objects.all().order_by('-created_at')
    serializer_class = MemoryEmbeddingSerializer

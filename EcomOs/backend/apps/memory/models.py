from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
try:
    from pgvector.django import VectorField
except ImportError:
    VectorField = None

class MemoryEmbedding(models.Model):
    class MemoryType(models.TextChoices):
        SHORT_TERM = 'SHORT_TERM', _('Short Term')
        LONG_TERM = 'LONG_TERM', _('Long Term')
        EPISODIC = 'EPISODIC', _('Episodic')
        SEMANTIC = 'SEMANTIC', _('Semantic')

    agent = models.ForeignKey('agents.Agent', related_name='memory_entries', on_delete=models.CASCADE, null=True, blank=True)
    memory_type = models.CharField(max_length=50, choices=MemoryType.choices, default=MemoryType.SEMANTIC)
    content = models.TextField()
    
    # Use VectorField if available, otherwise fallback to JSONField for development
    if VectorField:
        embedding = VectorField(dimensions=settings.MEMORY_VECTOR_DIMENSIONS, null=True, blank=True)
    else:
        embedding = models.JSONField(null=True, blank=True, help_text="Vector embedding (list of floats)")
    
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.memory_type} memory: {self.content[:50]}..."

    class Meta:
        verbose_name = _('Memory Embedding')
        verbose_name_plural = _('Memory Embeddings')

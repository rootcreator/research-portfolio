from rest_framework import serializers
from .models import MemoryEmbedding

class MemoryEmbeddingSerializer(serializers.ModelSerializer):
    agent_name = serializers.SerializerMethodField()

    class Meta:
        model = MemoryEmbedding
        fields = '__all__'

    def get_agent_name(self, obj):
        return obj.agent.name if obj.agent else "Global"

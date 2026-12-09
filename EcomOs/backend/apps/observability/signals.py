from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import ExecutionLog, ReasoningTrace
from .serializers import ExecutionLogSerializer, ReasoningTraceSerializer

@receiver(post_save, sender=ExecutionLog)
def broadcast_log(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        serializer = ExecutionLogSerializer(instance)
        
        async_to_sync(channel_layer.group_send)(
            "traces_all",
            {
                "type": "trace_message",
                "message": {
                    "type": "log",
                    "data": serializer.data
                }
            }
        )

@receiver(post_save, sender=ReasoningTrace)
def broadcast_trace(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        serializer = ReasoningTraceSerializer(instance)
        
        async_to_sync(channel_layer.group_send)(
            "traces_all",
            {
                "type": "trace_message",
                "message": {
                    "type": "trace",
                    "data": serializer.data
                }
            }
        )

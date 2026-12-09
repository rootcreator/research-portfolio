from django.db import models
from django.utils.translation import gettext_lazy as _

class PerformanceMetric(models.Model):
    class MetricType(models.TextChoices):
        PNL = 'PNL', _('Profit and Loss')
        EXPOSURE = 'EXPOSURE', _('Risk Exposure')
        LATENCY = 'LATENCY', _('Execution Latency')
        ACCURACY = 'ACCURACY', _('Agent Accuracy')
        FAILURE_RATE = 'FAILURE_RATE', _('Failure Rate')

    agent = models.ForeignKey('agents.Agent', related_name='metrics', on_delete=models.CASCADE, null=True, blank=True)
    metric_type = models.CharField(max_length=50, choices=MetricType.choices)
    value = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.metric_type}: {self.value} ({self.timestamp})"

from django.db import models
from django.utils.translation import gettext_lazy as _

class ReasoningTrace(models.Model):
    workflow = models.ForeignKey('agents.Workflow', related_name='traces', on_delete=models.CASCADE)
    agent = models.ForeignKey('agents.Agent', related_name='traces', on_delete=models.SET_NULL, null=True, blank=True)
    trace_hash = models.CharField(max_length=255, null=True, blank=True)
    confidence = models.FloatField(default=0.0)
    reasoning = models.TextField()
    input_context = models.JSONField(default=dict, blank=True)
    decisions = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Trace {self.id} for Workflow {self.workflow_id}"

class ExecutionLog(models.Model):
    class LogLevel(models.TextChoices):
        DEBUG = 'DEBUG', _('Debug')
        INFO = 'INFO', _('Info')
        WARNING = 'WARNING', _('Warning')
        ERROR = 'ERROR', _('Error')
        CRITICAL = 'CRITICAL', _('Critical')

    workflow = models.ForeignKey('agents.Workflow', related_name='logs', on_delete=models.CASCADE, null=True, blank=True)
    service = models.CharField(max_length=100)
    log_level = models.CharField(max_length=50, choices=LogLevel.choices, default=LogLevel.INFO)
    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.log_level}] {self.service}: {self.message[:50]}..."

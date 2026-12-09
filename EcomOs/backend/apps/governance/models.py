from django.db import models
from django.utils.translation import gettext_lazy as _

class GovernanceEvent(models.Model):
    class EventType(models.TextChoices):
        POLICY_VIOLATION = 'POLICY_VIOLATION', _('Policy Violation')
        ANOMALY_DETECTED = 'ANOMALY_DETECTED', _('Anomaly Detected')
        SYSTEM_PAUSE = 'SYSTEM_PAUSE', _('System Pause')
        EMERGENCY_RESUME = 'EMERGENCY_RESUME', _('Emergency Resume')
        ROLLBACK_TRIGGERED = 'ROLLBACK_TRIGGERED', _('Rollback Triggered')
        APPROVAL_REQUESTED = 'APPROVAL_REQUESTED', _('Approval Requested')
        ACTION_REJECTED = 'ACTION_REJECTED', _('Action Rejected')
        ACTION_EXECUTED = 'ACTION_EXECUTED', _('Action Executed')

    class Severity(models.TextChoices):
        LOW = 'LOW', _('Low')
        MEDIUM = 'MEDIUM', _('Medium')
        HIGH = 'HIGH', _('High')
        CRITICAL = 'CRITICAL', _('Critical')

    event_type = models.CharField(max_length=50, choices=EventType.choices)
    workflow = models.ForeignKey('agents.Workflow', on_delete=models.SET_NULL, null=True, blank=True)
    severity = models.CharField(max_length=50, choices=Severity.choices, default=Severity.MEDIUM)
    payload = models.JSONField(default=dict, blank=True)
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.event_type} ({self.severity})"

class Policy(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    rule_definition = models.JSONField(default=dict, help_text="Structured rules for the policy engine.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class SystemGovernanceState(models.Model):
    """
    Global circuit breaker state for the entire AgentOS.
    Only one instance should exist.
    """
    is_paused = models.BooleanField(default=False)
    reason = models.TextField(blank=True, null=True)
    updated_by = models.CharField(max_length=255, default="System")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "System Governance State"

    @classmethod
    def get_state(cls):
        state, created = cls.objects.get_or_create(id=1)
        return state

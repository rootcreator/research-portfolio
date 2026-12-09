from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid

class Agent(models.Model):
    class AgentType(models.TextChoices):
        PLANNER = 'PLANNER', _('Planner')
        RESEARCH = 'RESEARCH', _('Research')
        RISK = 'RISK', _('Risk')
        EXECUTION = 'EXECUTION', _('Execution')
        MONITORING = 'MONITORING', _('Monitoring')
        GOVERNANCE = 'GOVERNANCE', _('Governance')

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', _('Active')
        INACTIVE = 'INACTIVE', _('Inactive')
        BUSY = 'BUSY', _('Busy')
        FAILED = 'FAILED', _('Failed')

    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, choices=AgentType.choices)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.ACTIVE)
    permissions = models.JSONField(default=dict, blank=True)
    wallet_id = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.type})"

class Workflow(models.Model):
    class Status(models.TextChoices):
        CREATED = 'CREATED', _('Created')
        QUEUED = 'QUEUED', _('Queued')
        RUNNING = 'RUNNING', _('Running')
        WAITING_APPROVAL = 'WAITING_APPROVAL', _('Waiting Approval')
        EXECUTING = 'EXECUTING', _('Executing')
        COMPLETED = 'COMPLETED', _('Completed')
        FAILED = 'FAILED', _('Failed')
        PAUSED = 'PAUSED', _('Paused')
        ROLLED_BACK = 'ROLLED_BACK', _('Rolled Back')
        KILLED = 'KILLED', _('Killed')

    class Priority(models.TextChoices):
        LOW = 'LOW', _('Low')
        MEDIUM = 'MEDIUM', _('Medium')
        HIGH = 'HIGH', _('High')
        CRITICAL = 'CRITICAL', _('Critical')

    objective = models.TextField()
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.CREATED)
    priority = models.CharField(max_length=50, choices=Priority.choices, default=Priority.MEDIUM)
    created_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Workflow {self.id}: {self.objective[:50]}..."

class WorkflowTask(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        IN_PROGRESS = 'IN_PROGRESS', _('In Progress')
        COMPLETED = 'COMPLETED', _('Completed')
        FAILED = 'FAILED', _('Failed')

    workflow = models.ForeignKey(Workflow, related_name='tasks', on_delete=models.CASCADE)
    agent = models.ForeignKey(Agent, related_name='tasks', on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.PENDING)
    input_payload = models.JSONField(default=dict, blank=True)
    output_payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Task {self.id} for Workflow {self.workflow_id}"


class Waitlist(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'waitlist'
        ordering = ['-created_at']
        verbose_name = _('Waitlist Entry')
        verbose_name_plural = _('Waitlist Entries')

    def __str__(self):
        return f"{self.email} ({self.status})"


from django.contrib import admin
from .models import GovernanceEvent, Policy, SystemGovernanceState

@admin.register(GovernanceEvent)
class GovernanceEventAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'severity', 'workflow', 'is_resolved', 'created_at')
    list_filter = ('event_type', 'severity', 'is_resolved')
    search_fields = ('payload',)

@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')

@admin.register(SystemGovernanceState)
class SystemGovernanceStateAdmin(admin.ModelAdmin):
    list_display = ('is_paused', 'updated_by', 'updated_at')
    list_filter = ('is_paused',)

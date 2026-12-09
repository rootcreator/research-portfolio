from django.contrib import admin
from .models import Agent, Workflow, WorkflowTask, Waitlist

@admin.register(Waitlist)
class WaitlistAdmin(admin.ModelAdmin):
    list_display = ('email', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('email',)
    ordering = ('-created_at',)
    actions = ['approve_waitlist', 'reject_waitlist']

    @admin.action(description='Mark selected entries as Approved')
    def approve_waitlist(self, request, queryset):
        queryset.update(status='approved')
        self.message_user(request, f"Successfully marked {queryset.count()} entries as Approved.")

    @admin.action(description='Mark selected entries as Rejected')
    def reject_waitlist(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f"Successfully marked {queryset.count()} entries as Rejected.")

@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'status', 'wallet_id', 'created_at')
    list_filter = ('type', 'status')
    search_fields = ('name', 'wallet_id')

@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    list_display = ('id', 'objective', 'status', 'priority', 'created_at')
    list_filter = ('status', 'priority')
    search_fields = ('objective',)

@admin.register(WorkflowTask)
class WorkflowTaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'workflow', 'agent', 'status', 'created_at')
    list_filter = ('status',)


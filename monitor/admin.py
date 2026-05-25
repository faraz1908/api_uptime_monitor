from django.contrib import admin
from .models import Monitor, PingLog, Incident

@admin.register(Monitor)
class MonitorAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'method', 'interval_minutes', 'is_active', 'created_at')
    list_filter = ('is_active', 'method')
    search_fields = ('name', 'url')

@admin.register(PingLog)
class PingLogAdmin(admin.ModelAdmin):
    list_display = ('monitor', 'response_code', 'response_time_ms', 'is_up', 'timestamp')
    list_filter = ('is_up', 'response_code', 'monitor')
    search_fields = ('monitor__name', 'error_message')
    
    # Logs ko edit karne ki zaroorat nahi hoti, isliye read-only banaya
    readonly_fields = ('monitor', 'response_code', 'response_time_ms', 'is_up', 'error_message', 'timestamp')

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ('monitor', 'status', 'started_at', 'resolved_at')
    list_filter = ('status', 'monitor')
    search_fields = ('monitor__name', 'error_details')
    ordering = ('-started_at',) # Newest incident sabse upar dikhega
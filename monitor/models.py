from django.db import models
from django.contrib.auth.models import User

class Monitor(models.Model):
    HTTP_METHODS = [('GET', 'GET'), ('POST', 'POST')]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    url = models.URLField()
    method = models.CharField(max_length=10, choices=HTTP_METHODS, default='GET')
    interval_minutes = models.IntegerField(default=5)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.url}"



class PingLog(models.Model):
    monitor = models.ForeignKey(Monitor, on_delete=models.CASCADE, related_name='logs')
    response_code = models.IntegerField(null=True, blank=True)
    response_time_ms = models.IntegerField(default=0)
    is_up = models.BooleanField()
    error_message = models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.monitor.name} - {self.timestamp} - Up: {self.is_up}"


class Incident(models.Model):
    STATUS_CHOICES = [('OPEN', 'Open'), ('RESOLVED', 'Resolved')]
    
    monitor = models.ForeignKey(Monitor, on_delete=models.CASCADE)
    error_details = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    started_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Incident: {self.monitor.name} is {self.status}"
import os
import django

# Django setup (sabse upar)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core_project.settings')
django.setup()

import pytest
from django.contrib.auth.models import User
from monitor.models import Monitor, Incident, PingLog
from monitor.tasks import check_api_uptime

@pytest.mark.django_db
def test_monitoring_system_logic(requests_mock): # <--- Yahan requests_mock ko as a fixture pass kiya
    # 1. Setup: Test user aur monitor create kiya
    user = User.objects.create_user(username="tester", password="password123")
    monitor = Monitor.objects.create(
        user=user, 
        name="Test API", 
        url="https://mytestwebsite.com/api", 
        method="GET"
    )

    # -------------------------------------------------------------
    # Case A: Testing UP Status (Mocking 200 OK)
    # -------------------------------------------------------------
    requests_mock.get("https://mytestwebsite.com/api", status_code=200)
    
    check_api_uptime(monitor.id)
    
    log_up = PingLog.objects.filter(monitor=monitor).latest('timestamp')
    assert log_up.is_up is True
    assert log_up.response_code == 200
    assert Incident.objects.filter(monitor=monitor, status='OPEN').exists() is False

    # -------------------------------------------------------------
    # Case B: Testing DOWN Status (Mocking 500 Server Error)
    # -------------------------------------------------------------
    # Purane mock ko overwrite karke 500 status set kiya
    requests_mock.get("https://mytestwebsite.com/api", status_code=500)
    
    check_api_uptime(monitor.id)
    
    # Ab check karenge latest log ko
    log_down = PingLog.objects.filter(monitor=monitor).latest('timestamp')
    assert log_down.is_up is False
    assert log_down.response_code == 500
    
    # Check karenge ki ticket open hua ya nahi
    assert Incident.objects.filter(monitor=monitor, status='OPEN').exists() is True
import requests
import logging
from celery import shared_task
from django.utils import timezone
from monitor.models import Monitor, PingLog, Incident

# settings.py me jo logger banaya tha, use initialize kiya
logger = logging.getLogger('monitoring')

@shared_task
def check_api_uptime(monitor_id):
    try:
        monitor = Monitor.objects.get(id=monitor_id)
    except Monitor.DoesNotExist:
        logger.error(f"DATABASE ERROR: Monitor ID {monitor_id} nahi mila.")
        return

    if not monitor.is_active:
        return

    start_time = timezone.now()
    is_up = False
    response_code = None
    error_msg = ""

    try:
        # 10 seconds ka strict timeout rakha hai taaki worker hang na ho
        response = requests.request(monitor.method, monitor.url, timeout=10)
        response_code = response.status_code
        
        if 200 <= response_code < 400:
            is_up = True
        else:
            error_msg = f"Bad Status Code: {response_code}"
            
    except requests.exceptions.Timeout:
        error_msg = "Timeout Error: Target server ne 10 seconds me reply nahi kiya"
        logger.warning(f"TIMEOUT: {monitor.url}")
        
    except requests.exceptions.SSLError:
        error_msg = "SSL Error: Target website ka SSL certificate expired ya invalid hai"
        logger.error(f"SSL FAILURE: {monitor.url}")
        
    except requests.exceptions.ConnectionError:
        error_msg = "Connection Error: DNS fail ho gaya ya server down hai"
        logger.error(f"CONNECTION FAILURE: {monitor.url}")
        
    except Exception as e:
        error_msg = f"Unexpected Crash: {str(e)}"
        # exc_info=True se poora error stacktrace log file me print ho jayega debugging ke liye
        logger.critical(f"CRITICAL SYSTEM ERROR: {str(e)}", exc_info=True)

    end_time = timezone.now()
    # Miliseconds me calculate kiya duration
    duration = int((end_time - start_time).total_seconds() * 1000) if is_up else 0

    # 1. Log response data into Database
    PingLog.objects.create(
        monitor=monitor,
        response_code=response_code,
        response_time_ms=duration,
        is_up=is_up,
        error_message=error_msg
    )

    # 2. Incident Management Logic (Automatic Alert Open/Close)
    handle_incident(monitor, is_up, error_msg)


def handle_incident(monitor, is_up, error_msg):
    # Check karo kya pehle se is monitor ka koi ticket open hai?
    active_incident = Incident.objects.filter(monitor=monitor, status='OPEN').first()

    if not is_up and not active_incident:
        # Agar site down hai aur ticket open nahi hai -> Naya incident banao
        Incident.objects.create(monitor=monitor, error_details=error_msg, status='OPEN')
        logger.warning(f"ALERT: New Incident Opened for {monitor.name}")
        
    elif is_up and active_incident:
        # Agar site wapas up ho gayi aur ticket open tha -> Incident ko resolve karo
        active_incident.status = 'RESOLVED'
        active_incident.resolved_at = timezone.now()
        active_incident.save()
        logger.info(f"RESOLVED: Incident closed for {monitor.name}")
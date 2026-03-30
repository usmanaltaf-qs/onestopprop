"""
Celery application configuration.
"""
from celery import Celery

from app.config import settings

celery_app = Celery(
    "onestopprop",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.reminder_checker"]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/London",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes max per task
    worker_prefetch_multiplier=1,
    worker_concurrency=4,
)

# Celery beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    "check-contract-reminders-daily": {
        "task": "app.tasks.reminder_checker.check_all_reminders",
        "schedule": 86400.0,  # 24 hours in seconds
        "options": {"queue": "reminders"}
    },
}

import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("project")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "cleanup-old-notifications-daily": {
        "task": "apps.notifications.tasks.cleanup_old_notifications_task",
        "schedule": crontab(hour=3, minute=0),
    }
}

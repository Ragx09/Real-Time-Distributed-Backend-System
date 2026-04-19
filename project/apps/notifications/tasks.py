import logging
from datetime import timedelta
from asgiref.sync import async_to_sync
from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone
from channels.layers import get_channel_layer
from .models import Notification


logger = logging.getLogger("project")
User = get_user_model()


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5)
def send_notification_task(self, user_id, message, payload=None):
    payload = payload or {}
    notification, _created = Notification.objects.get_or_create(
        recipient_id=user_id,
        message=message,
        payload=payload,
    )
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"user_{user_id}",
        {
            "type": "push.message",
            "message_type": "notification",
            "payload": {
                "id": notification.id,
                "message": notification.message,
                "payload": notification.payload,
                "is_read": notification.is_read,
                "created_at": notification.created_at.isoformat(),
            },
        },
    )
    logger.info("Notification delivered to user_id=%s", user_id)
    return notification.id


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5)
def cleanup_old_notifications_task(self):
    deleted_count, _ = Notification.objects.filter(
        created_at__lt=timezone.now() - timedelta(days=30)
    ).delete()
    logger.info("Deleted old notifications count=%s", deleted_count)
    return deleted_count


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5)
def broadcast_notification_task(self, message, payload=None):
    payload = payload or {}
    channel_layer = get_channel_layer()
    user_ids = User.objects.values_list("id", flat=True)
    for user_id in user_ids:
        send_notification_task.delay(user_id, message, payload)
    async_to_sync(channel_layer.group_send)(
        "broadcast_notifications",
        {
            "type": "push.message",
            "message_type": "notification",
            "payload": {"message": message, "payload": payload},
        },
    )
    logger.info("Broadcast notification enqueued")
    return True

import logging
from asgiref.sync import async_to_sync
from celery import shared_task
from channels.layers import get_channel_layer


logger = logging.getLogger("project")


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5)
def process_event_task(self, event_data):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "events",
        {
            "type": "push.message",
            "message_type": "event",
            "payload": event_data,
        },
    )
    logger.info("Processed event title=%s", event_data.get("title"))
    return event_data

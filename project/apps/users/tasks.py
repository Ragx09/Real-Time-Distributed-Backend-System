import logging
from celery import shared_task


logger = logging.getLogger("project")


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5)
def noop_user_task(self, user_id):
    logger.info("Processed noop task for user_id=%s", user_id)
    return {"user_id": user_id}

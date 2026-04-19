from celery import shared_task


@shared_task
def noop_realtime_task():
    return True

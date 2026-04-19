from django.urls import path
from apps.notifications.consumers import NotificationConsumer
from apps.events.consumers import EventConsumer


websocket_urlpatterns = [
    path("ws/notifications/", NotificationConsumer.as_asgi()),
    path("ws/events/", EventConsumer.as_asgi()),
]

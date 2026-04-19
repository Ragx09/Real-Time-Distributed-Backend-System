from django.core.cache import cache
from rest_framework import generics, permissions
from .models import Event
from .serializers import EventSerializer
from .tasks import process_event_task
from apps.notifications.tasks import broadcast_notification_task


class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Event.objects.select_related("created_by").all()

    def perform_create(self, serializer):
        event = serializer.save(created_by=self.request.user)
        event_payload = {
            "id": event.id,
            "event_type": event.event_type,
            "title": event.title,
            "data": event.data,
            "created_at": event.created_at.isoformat(),
            "created_by": self.request.user.username,
        }
        process_event_task.delay(event_payload)
        broadcast_notification_task.delay(
            f"New event created: {event.title}",
            {"event_id": event.id, "event_type": event.event_type},
        )
        cache.set(f"event:{event.id}", event_payload, timeout=60)

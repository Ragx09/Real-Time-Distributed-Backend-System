from django.conf import settings
from django.db import models


class Event(models.Model):
    EVENT_TYPES = (
        ("system", "System"),
        ("notification", "Notification"),
        ("user", "User"),
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="events",
        on_delete=models.CASCADE,
    )
    event_type = models.CharField(max_length=32, choices=EVENT_TYPES, db_index=True)
    title = models.CharField(max_length=120)
    data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["event_type", "created_at"]),
            models.Index(fields=["created_by", "created_at"]),
        ]

    def __str__(self):
        return f"Event<{self.event_type}:{self.title}>"

from django.core.cache import cache
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Notification
from .serializers import MarkReadSerializer, NotificationSerializer


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    def list(self, request, *args, **kwargs):
        cache_key = f"notifications:{request.user.id}:{request.query_params.get('page', 1)}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)
        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=30)
        return response


class NotificationReadView(generics.UpdateAPIView):
    serializer_class = MarkReadSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["patch"]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_read = True
        instance.save(update_fields=["is_read"])
        return Response(NotificationSerializer(instance).data, status=status.HTTP_200_OK)

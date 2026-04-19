from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("api/auth/", include("apps.users.urls")),
    path("api/notifications/", include("apps.notifications.urls")),
    path("api/events/", include("apps.events.urls")),
    path("api/realtime/", include("apps.realtime.urls")),
]

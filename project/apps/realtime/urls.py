from django.urls import path
from .views import realtime_info


urlpatterns = [
    path("", realtime_info, name="realtime-info"),
]

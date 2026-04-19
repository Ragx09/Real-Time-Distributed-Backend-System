from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health_check(request):
    return JsonResponse(
        {
            "status": "ok",
            "debug": settings.DEBUG,
            "service": "real-time-distributed-backend",
        }
    )

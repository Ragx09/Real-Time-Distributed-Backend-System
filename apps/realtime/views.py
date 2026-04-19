from django.http import JsonResponse


def realtime_info(request):
    return JsonResponse(
        {
            "websockets": [
                "/ws/notifications/",
                "/ws/events/",
            ]
        }
    )

import json
import logging
import time
from django.http import JsonResponse


logger = logging.getLogger("project")


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started_at = time.perf_counter()
        response = self.get_response(request)
        duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
        logger.info(
            json.dumps(
                {
                    "type": "request",
                    "method": request.method,
                    "path": request.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                }
            )
        )
        return response


class ErrorHandlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except Exception as exc:
            logger.exception(
                json.dumps(
                    {
                        "type": "unhandled_error",
                        "path": request.path,
                        "error": str(exc),
                    }
                )
            )
            return JsonResponse({"detail": "Internal server error"}, status=500)

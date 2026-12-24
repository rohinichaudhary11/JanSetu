from rest_framework.views import exception_handler as drf_exception_handler


def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return response
    if isinstance(response.data, dict) and "detail" in response.data:
        detail = str(response.data["detail"])
    else:
        detail = "Request validation failed" if response.status_code == 400 else "Request failed"
    request = context.get("request")
    request_id = getattr(request, "request_id", None) or response.headers.get("X-Request-ID", "django-request")
    response.data = {
        "detail": detail,
        "error": {
            "code": "VALIDATION_ERROR" if response.status_code == 400 else "REQUEST_ERROR",
            "message": detail,
            "details": response.data if isinstance(response.data, dict) else [],
            "request_id": request_id,
        },
    }
    return response

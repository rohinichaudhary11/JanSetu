from uuid import uuid4
from time import perf_counter


class RequestIDMiddleware:
    """Preserve the existing X-Request-ID response contract."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = perf_counter()
        supplied_request_id = request.headers.get("X-Request-ID", "").strip()
        request.request_id = supplied_request_id[:128] or uuid4().hex
        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id
        response["X-Response-Time-ms"] = f"{(perf_counter() - started) * 1000:.2f}"
        return response

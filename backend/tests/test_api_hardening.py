import os
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
import pytest

django.setup()

from django.http import HttpResponse
from django.test import Client
from rest_framework.exceptions import ValidationError

from apps.core.exceptions import exception_handler
from apps.incidents.serializers import IncidentWriteSerializer
from apps.core.middleware import RequestIDMiddleware
from apps.incidents.views import _distance_km
from services.rag.knowledge import search_knowledge


def test_validation_error_preserves_request_id_in_json_envelope():
    request = SimpleNamespace(request_id="request-123")
    response = exception_handler(ValidationError({"name": ["required"]}), {"request": request})

    assert response.data["error"]["request_id"] == "request-123"
    assert response.data["error"]["code"] == "VALIDATION_ERROR"


def test_unknown_api_route_returns_request_id_header():
    response = Client().get("/api/v1/does-not-exist", HTTP_X_REQUEST_ID="client-request")

    assert response.status_code == 404
    assert response["X-Request-ID"] == "client-request"
    assert float(response["X-Response-Time-ms"]) >= 0


def test_knowledge_search_rejects_blank_queries_without_touching_storage():
    with patch("services.rag.knowledge.KnowledgeChunk.objects") as manager:
        assert search_knowledge("   ") == []
        manager.all.assert_not_called()


def test_knowledge_search_handles_stopword_only_fallback_content():
    row = SimpleNamespace(
        id="chunk-1",
        document_id="doc-1",
        content="the and of",
        document=SimpleNamespace(title="Guide", organisation="City", category="Safety", source_url=None, verification_status="Unverified"),
        page_number=1,
    )
    manager = SimpleNamespace(select_related=lambda *_: SimpleNamespace(all=lambda: [row]))
    with patch("services.rag.knowledge.search_chunks", return_value=[]), patch("services.rag.knowledge.KnowledgeChunk.objects", manager):
        assert search_knowledge("the") == []


def test_incident_serializer_rejects_negative_rainfall():
    serializer = IncidentWriteSerializer()

    try:
        serializer.validate({"rainfall_mm": -1})
    except ValidationError as error:
        assert "rainfall_mm" in error.detail
    else:
        raise AssertionError("negative rainfall should be rejected")


def test_request_id_is_bounded_before_returning_to_clients():
    request = SimpleNamespace(headers={"X-Request-ID": "x" * 300})
    response = RequestIDMiddleware(lambda _: HttpResponse("ok"))(request)

    assert len(request.request_id) == 128
    assert len(response["X-Request-ID"]) == 128


def test_distance_helper_returns_zero_for_same_coordinates():
    assert _distance_km(28.9845, 77.7064, 28.9845, 77.7064) == 0


def test_distance_helper_is_symmetric():
    first = _distance_km(28.9845, 77.7064, 29.0, 77.8)
    second = _distance_km(29.0, 77.8, 28.9845, 77.7064)

    assert first == second


def test_serializer_strips_incident_title_whitespace():
    serializer = IncidentWriteSerializer()

    assert serializer.validate_title("  Broken streetlight  ") == "Broken streetlight"


def test_serializer_rejects_short_incident_titles():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="at least 3 characters"):
        serializer.validate_title("ab")


def test_serializer_rejects_invalid_pincode():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="six digits"):
        serializer.validate_pincode("1234")


def test_serializer_rejects_unsupported_incident_category():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="not supported"):
        serializer.validate_incident_type("Unsupported category")


def test_serializer_rejects_out_of_range_latitude():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="between -90 and 90"):
        serializer.validate({"latitude": 91})


def test_serializer_rejects_out_of_range_longitude():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="between -180 and 180"):
        serializer.validate({"longitude": 181})


def test_serializer_rejects_confidence_above_one():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="between 0 and 1"):
        serializer.validate({"confidence": 1.1})


def test_serializer_rejects_future_report_dates():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="future"):
        serializer.validate_reported_at(datetime.now(timezone.utc).replace(year=2035))


def test_serializer_rejects_naive_report_dates():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="timezone offset"):
        serializer.validate_reported_at(datetime(2026, 1, 1))


def test_serializer_accepts_current_timezone_aware_report_date():
    serializer = IncidentWriteSerializer()
    reported_at = datetime.now(timezone.utc)

    assert serializer.validate_reported_at(reported_at) == reported_at


def test_serializer_rejects_negative_rainfall_with_clear_message():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="must not be negative"):
        serializer.validate({"rainfall_mm": -0.01})


def test_blank_knowledge_search_skips_semantic_backend():
    with patch("services.rag.knowledge.search_chunks") as semantic:
        assert search_knowledge("") == []
        semantic.assert_not_called()


def test_request_id_is_generated_when_client_omits_header():
    request = SimpleNamespace(headers={})
    response = RequestIDMiddleware(lambda _: HttpResponse("ok"))(request)

    assert len(request.request_id) == 32
    assert response["X-Request-ID"] == request.request_id


def test_request_id_trims_client_whitespace():
    request = SimpleNamespace(headers={"X-Request-ID": "  trace-42  "})
    response = RequestIDMiddleware(lambda _: HttpResponse("ok"))(request)

    assert request.request_id == "trace-42"
    assert response["X-Request-ID"] == "trace-42"


def test_distance_helper_handles_antipodal_longitude_wrap():
    distance = _distance_km(0, 179.9, 0, -179.9)

    assert distance < 25


def test_serializer_normalizes_description_whitespace():
    serializer = IncidentWriteSerializer()

    assert serializer.validate_description("  Road blocked near school  ") == "Road blocked near school"


def test_serializer_rejects_empty_descriptions():
    serializer = IncidentWriteSerializer()

    with pytest.raises(ValidationError, match="must not be empty"):
        serializer.validate_description("   ")


def test_serializer_accepts_zero_rainfall():
    serializer = IncidentWriteSerializer()

    assert serializer.validate({"rainfall_mm": 0})["rainfall_mm"] == 0


def test_database_health_reports_503_without_leaking_the_error():
    from apps.core.views import DatabaseHealthView
    from rest_framework.test import APIRequestFactory

    request = APIRequestFactory().get("/api/v1/health/database")
    with patch("apps.core.views.connection") as connection:
        connection.cursor.side_effect = RuntimeError("password=secret")
        response = DatabaseHealthView.as_view()(request)

    assert response.status_code == 503
    assert response.data == {"status": "unavailable", "service": "postgresql"}

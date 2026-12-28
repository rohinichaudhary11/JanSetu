import os
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIRequestFactory, force_authenticate


def make_user(role):
    return SimpleNamespace(id="user-1", is_authenticated=True, account_status="active", role_id="r1", role=SimpleNamespace(role_name=role))


def _map(query, rows):
    from apps.incidents.views import MapIncidentsView

    request = APIRequestFactory().get("/api/v1/maps/incidents", query)
    with patch("apps.incidents.views.settings.USE_GEODJANGO", False), patch("apps.incidents.views.filtered_incidents", return_value=rows), patch("apps.incidents.views.IncidentReadSerializer") as serializer:
        serializer.side_effect = lambda items, many: SimpleNamespace(data=[item.incident_id for item in items])
        return MapIncidentsView.as_view()(request)


def test_radius_search_reports_invalid_pagination():
    assert _map({"latitude": "28.9", "longitude": "77.7", "page": "abc"}, []).status_code == 422


def test_radius_search_returns_nearest_incidents_first():
    def row(incident_id, latitude):
        return SimpleNamespace(id=incident_id, incident_id=incident_id, latitude=latitude, longitude=77.7, reported_at=datetime(2026, 1, 1, tzinfo=timezone.utc))

    response = _map({"latitude": "28.9", "longitude": "77.7"}, [row("far", 29.0), row("near", 28.901)])

    assert response.data["items"] == ["near", "far"]


def test_pagination_params_defaults_and_limits():
    import pytest
    from apps.incidents.views import _pagination_params

    assert _pagination_params(SimpleNamespace(query_params={})) == (1, 25)
    assert _pagination_params(SimpleNamespace(query_params={"page": "3", "page_size": "500"})) == (3, 500)
    for params in ({"page": "0"}, {"page_size": "0"}, {"page_size": "501"}, {"page": "x"}):
        with pytest.raises(ValueError):
            _pagination_params(SimpleNamespace(query_params=params))

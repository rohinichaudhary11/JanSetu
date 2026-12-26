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

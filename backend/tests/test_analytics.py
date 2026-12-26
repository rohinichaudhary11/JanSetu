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


def test_csv_export_neutralises_formulas():
    from apps.analytics.services import csv_export

    row = SimpleNamespace(incident_id="INC-1", title='=HYPERLINK("http://x")', incident_type="Other", locality="@home", severity="Low", status="New", department="Roads", reported_at=datetime.now(timezone.utc))
    with patch("apps.analytics.services.Incident.objects") as incidents:
        incidents.filter.return_value.order_by.return_value = [row]
        output = csv_export("Meerut")

    assert "'=HYPERLINK" in output
    assert "'@home" in output


def test_export_filename_is_sanitised():
    from apps.analytics.views import CSVView

    request = APIRequestFactory().get("/api/v1/export", {"city": "New Delhi\r\n;x=1"})
    with patch("apps.analytics.views.csv_export", return_value=""):
        response = CSVView.as_view()(request)

    assert response["Content-Disposition"] == "attachment; filename=jansetu-new-delhi-x-1-incidents.csv"


def test_trends_cutoff_starts_at_midnight():
    from apps.analytics.services import trends

    with patch("apps.analytics.services.Incident.objects") as incidents:
        incidents.filter.return_value = []
        trends("Meerut", 7)

    cutoff = incidents.filter.call_args.kwargs["reported_at__gte"]
    assert (cutoff.hour, cutoff.minute, cutoff.second, cutoff.microsecond) == (0, 0, 0, 0)

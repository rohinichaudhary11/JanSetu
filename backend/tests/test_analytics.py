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


def test_data_source_test_view_records_a_sync_log():
    from apps.analytics.views import DataSourceTestView

    source = SimpleNamespace(is_synthetic=True, record_count=12)
    request = APIRequestFactory().post("/api/v1/data-sources/demo/test")
    with patch("apps.analytics.views.source_logs", return_value=(source, [])), patch("apps.analytics.views.DataSyncLog") as log_model, patch("apps.analytics.views.DataSyncLogSerializer") as serializer:
        log_model.objects.create.return_value = SimpleNamespace()
        serializer.return_value.data = {"status": "ok"}
        response = DataSourceTestView.as_view()(request, source_key="demo")

    assert response.status_code == 201
    assert log_model.objects.create.call_args.kwargs["status"] == "ok"
    assert log_model.objects.create.call_args.kwargs["records_seen"] == 12


def test_pdf_report_renders_with_type_breakdown():
    from apps.analytics import services

    data = {"generated_at": "now", "total": 3, "by_severity": {"Low": 1, "High": 2}, "by_type": {"Other": 1, "Tree Fall": 2}}
    with patch.object(services, "summary", return_value=data):
        assert services.pdf_report("Meerut").startswith(b"%PDF")


def test_csv_safe_only_prefixes_formula_triggers():
    from apps.analytics.services import _csv_safe

    for value in ("=1+1", "+1", "-1", "@SUM(A1)", "\tcmd", "\rcmd"):
        assert _csv_safe(value) == f"'{value}"
    assert _csv_safe("Road Damage") == "Road Damage"
    assert _csv_safe(42) == "42"


def test_filename_slug_falls_back_when_nothing_is_left():
    from apps.analytics.views import _filename_slug

    assert _filename_slug("Navi Mumbai") == "navi-mumbai"
    assert _filename_slug("///") == "city"

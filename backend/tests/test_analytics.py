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

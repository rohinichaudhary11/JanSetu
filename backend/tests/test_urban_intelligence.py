import os
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from services.ml.anomaly import anomaly_summary
from services.ml.duplicate_detection import duplicate_candidates
from services.ml.risk import risk_assessment


def test_risk_baseline_is_explicit_and_bounded():
    result = risk_assessment(SimpleNamespace(severity="Critical", rainfall_mm=-12, is_synthetic=True), -5)

    assert result["risk_category"] in {"Low", "Moderate", "High", "Critical"}
    assert result["risk_score"] == 0.5225
    assert result["is_synthetic_data"] is True
    assert "not an XGBoost model" in result["method"]


def test_duplicate_detection_handles_punctuation_only_reports():
    incident = SimpleNamespace(
        id="new", title="!!!", description="???", latitude=39.0, longitude=-77.0,
        reported_at=datetime.now(timezone.utc),
    )
    existing = SimpleNamespace(
        id="old", incident_id="INC-1", title="...", description="---",
        latitude=39.0, longitude=-77.0, reported_at=incident.reported_at,
        incident_type="Other",
    )
    manager = SimpleNamespace(exclude=lambda **_: SimpleNamespace(filter=lambda **__: [existing]))

    with patch("services.ml.duplicate_detection.Incident.objects", manager):
        assert duplicate_candidates(incident) == []


def test_anomaly_summary_fills_missing_calendar_days_and_marks_method():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = [SimpleNamespace(reported_at=start + timedelta(days=offset)) for offset in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)]
    manager = SimpleNamespace(filter=lambda **_: rows)

    with patch("services.ml.anomaly.Incident.objects", manager):
        result = anomaly_summary("Test city")

    assert len(result) == 10
    assert all("method" in item for item in result)
    assert all(item["count"] == 1 for item in result)
    assert not any(item["anomaly"] for item in result)


def test_anomaly_summary_returns_empty_for_city_without_incidents():
    with patch("services.ml.anomaly.Incident.objects", SimpleNamespace(filter=lambda **_: [])):
        assert anomaly_summary("Empty city") == []


def test_risk_category_thresholds():
    def category(severity, rainfall_mm=0, locality_count=0):
        return risk_assessment(SimpleNamespace(severity=severity, rainfall_mm=rainfall_mm, is_synthetic=False), locality_count)["risk_category"]

    assert category("Low") == "Low"
    assert category("Medium") == "Low"
    assert category("Medium", 50, 50) == "Moderate"
    assert category("High", 60, 50) == "High"
    assert category("Critical", 100, 100) == "Critical"


def test_risk_factors_sum_to_the_score_and_unknown_severity_defaults_low():
    result = risk_assessment(SimpleNamespace(severity="Unrecognised", rainfall_mm=None, is_synthetic=False), 0)

    assert result["risk_score"] == 0.11
    assert round(sum(factor["contribution"] for factor in result["factors"]), 4) == result["risk_score"]


def test_distance_km_is_zero_for_identical_points_and_symmetric():
    from services.ml.duplicate_detection import distance_km

    assert distance_km(28.98, 77.7, 28.98, 77.7) == 0
    assert round(distance_km(28.98, 77.7, 29.0, 77.75), 6) == round(distance_km(29.0, 77.75, 28.98, 77.7), 6)
    assert 110 < distance_km(0, 0, 1, 0) < 112


def test_duplicate_candidates_with_non_positive_limit_returns_nothing():
    incident = SimpleNamespace(id="new")

    assert duplicate_candidates(incident, limit=0) == []

from collections import Counter
from datetime import timedelta

from sklearn.ensemble import IsolationForest

from apps.incidents.models import Incident


def anomaly_summary(city: str = "Meerut") -> list[dict]:
    rows = list(Incident.objects.filter(city=city))
    by_day = Counter(row.reported_at.date().isoformat() for row in rows)
    if not by_day:
        return []
    start = min(row.reported_at.date() for row in rows)
    end = max(row.reported_at.date() for row in rows)
    dates = [(start + timedelta(days=offset)).isoformat() for offset in range((end - start).days + 1)]
    counts = [by_day[date] for date in dates]
    # Isolation Forest needs enough varied observations; otherwise report
    # observed counts without implying a statistically meaningful anomaly.
    if len(counts) < 7 or len(set(counts)) < 2:
        return [{"date": date, "count": by_day[date], "anomaly": False, "score": 0, "method": "Insufficient varied history; no anomaly model applied"} for date in dates]
    sample_count = len(counts)
    contamination = min(0.15, max(0.05, 1 / sample_count))
    features = [[count] for count in counts]
    model = IsolationForest(contamination=contamination, n_estimators=200, random_state=20261128).fit(features)
    scores = model.decision_function(features)
    labels = model.predict(features)
    return [{"date": date, "count": counts[index], "anomaly": bool(label == -1), "score": round(float(-scores[index]), 4), "method": "Isolation Forest on daily incident counts"} for index, (date, label) in enumerate(zip(dates, labels))]

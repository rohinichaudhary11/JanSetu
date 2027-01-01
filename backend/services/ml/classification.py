from uuid import uuid4

from django.db import transaction
from .model_evaluation import build_model

from apps.incidents.models import Incident, MLPrediction

MODEL_NAME = "tfidf-logistic-incident-classifier"
MODEL_VERSION = "0.1.0"
RANDOM_STATE = 20261128


def classify_incident(incident: Incident) -> MLPrediction:
    # Exclude the target to prevent a trivially optimistic self-prediction.
    """Predict an incident's category from the other recorded incidents."""
    rows = list(Incident.objects.exclude(pk=incident.pk).order_by("id"))
    labels = [row.incident_type for row in rows]
    if len(set(labels)) < 2 or not rows:
        raise ValueError("At least two incident categories are required for classification")
    if not (f"{incident.title} {incident.description}").strip():
        raise ValueError("Incident text is required for classification")
    texts = [f"{row.title} {row.description}" for row in rows]
    # Down-weight very frequent categories while retaining the established
    # TF-IDF + Logistic Regression model and deterministic configuration.
    model = build_model(RANDOM_STATE)
    model.set_params(classifier__class_weight="balanced")
    model.fit(texts, labels)
    probabilities = model.predict_proba([f"{incident.title} {incident.description}"])[0]
    ranked = probabilities.argsort()[::-1][:3]
    alternatives = [{"category": model.classes_[index], "confidence": round(float(probabilities[index]), 4)} for index in ranked]
    with transaction.atomic():
        return MLPrediction.objects.create(
            id=str(uuid4()),
            incident=incident,
            model_name=MODEL_NAME,
            model_version=MODEL_VERSION,
            predicted_category=alternatives[0]["category"],
            confidence=alternatives[0]["confidence"],
            alternatives=alternatives,
            is_synthetic_training=all(row.is_synthetic for row in rows),
        )

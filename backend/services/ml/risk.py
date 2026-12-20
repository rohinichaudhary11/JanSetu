def risk_assessment(incident, locality_count: int) -> dict:
    severity_score = {"Low": 0.2, "Medium": 0.45, "High": 0.72, "Critical": 0.95}.get(incident.severity, 0.2)
    rainfall_mm = max(0.0, float(incident.rainfall_mm or 0))
    rainfall_score = min(rainfall_mm / 100, 1.0)
    recurrence_score = min(max(0, int(locality_count)) / 100, 1.0)
    score = round(min(0.55 * severity_score + 0.25 * rainfall_score + 0.20 * recurrence_score, 1), 4)
    category = "Critical" if score >= 0.8 else "High" if score >= 0.6 else "Moderate" if score >= 0.35 else "Low"
    return {
        "risk_category": category,
        "risk_score": score,
        "factors": [
            {"factor": "Severity", "contribution": round(0.55 * severity_score, 4)},
            {"factor": "Rainfall", "contribution": round(0.25 * rainfall_score, 4)},
            {"factor": "Locality frequency", "contribution": round(0.20 * recurrence_score, 4)},
        ],
        "method": "Explainable severity/rainfall/recurrence baseline; not an XGBoost model or calibrated probability.",
        "model_version": "explainable-baseline-0.2.0",
        "training_data": "none; deterministic rules use the persisted incident fields",
        "is_synthetic_data": incident.is_synthetic,
    }

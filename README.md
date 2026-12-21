<div align="center">

# JanSetu

### See, Sense, Stay Ahead

**AI-powered urban intelligence for citizens**

*देखें, समझें, आगे रहें*

Explore civic incidents, understand locality-level signals, and participate in building better communities.

[Open the JanSetu app](https://jansetu-india.vercel.app)

</div>

---

## What JanSetu does

JanSetu is a citizen-first civic information platform. Citizens can browse and report urban incidents, while civic teams can review summaries, maps, trends, classification suggestions, possible duplicates, and anomaly signals.

> JanSetu is an independent civic information platform. It is not a government authority and does not replace official emergency or public-service channels.

### Current capabilities

- Responsive React and TypeScript web application with a light visual theme.
- Django and Django REST Framework API for incidents, accounts, analytics, knowledge, predictions, and workflows.
- Leaflet maps with OpenStreetMap tiles and radius filtering.
- TF-IDF plus Logistic Regression incident classification with class balancing and persisted prediction provenance.
- NLP duplicate candidates using TF-IDF similarity together with distance and time-window constraints.
- Explainable severity, rainfall, and recurrence risk baseline; it is **not** an XGBoost model or a calibrated probability.
- Isolation Forest anomaly flags for daily incident counts when the available history is sufficiently varied.
- PostgreSQL/PostGIS configuration, with a non-GeoDjango compatibility mode for local development.

## Architecture

```text
React + TypeScript + Vite
        │ REST API
        ▼
Django + Django REST Framework
  ├── incidents, accounts, reports, analytics, predictions
  ├── scikit-learn intelligence services
  └── PostgreSQL + optional PostGIS spatial fields
        │
        └── OpenStreetMap tiles + Leaflet in the browser
```

There is no separate FastAPI service in the current repository. Django is the API boundary; adding a second application server would duplicate responsibilities without improving the existing module boundaries.

## Data provenance and model limitations

Records have an `is_synthetic` flag. Dashboard analytics report whether the underlying incident set is simulated or contains persisted non-synthetic records. A persisted record is not automatically an independently verified official observation. Configured third-party feeds are not assumed to be live, and no public authority feed is claimed unless a connector is actually configured and its provenance is recorded.

The included risk score is a deterministic, explainable baseline—not XGBoost, a forecast, or a calibrated probability. XGBoost is not currently a project dependency and the repository does not include a validated, labelled risk-training dataset. A production XGBoost model should only be introduced with versioned real-data provenance, leakage-safe temporal evaluation, calibration, and drift monitoring.

Classification and anomaly outputs are decision-support signals. Confirm reports through appropriate civic processes before taking action. Do not use them as emergency alerts or as evidence of an individual's conduct.

## Technology

| Layer | Technologies |
| --- | --- |
| Web | React 19, TypeScript, Vite, React Query |
| Maps | Leaflet, React Leaflet, OpenStreetMap |
| API | Python, Django 5.1, Django REST Framework |
| ML | scikit-learn, TF-IDF, Logistic Regression, Isolation Forest |
| Storage | PostgreSQL; optional PostGIS/GeoDjango |
| Deployment | Docker Compose, Vercel, Render-compatible configuration |

## Local development

### Requirements

- Node.js and npm
- Python 3.12 (other compatible versions may work)
- PostgreSQL for the full API experience; PostGIS and GDAL/GEOS are needed only for GeoDjango mode
- Docker Desktop is optional

Copy `.env.example` to `.env` and set local values. Do not commit secrets. The default local setup can use `USE_GEODJANGO=false` when GeoDjango system libraries are unavailable.

### Backend

```powershell
cd backend
python -m venv ..\.venv
..\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DJANGO_ENABLED="true"
$env:USE_GEODJANGO="false"
python manage.py check
python manage.py runserver 8001
```

The API is served under `http://localhost:8001/api/v1`. Existing production tables are mapped through explicit Django model definitions; review schema compatibility before applying database changes.

### Frontend

```powershell
cd frontend
npm ci
npm run dev
```

The Vite development server defaults to `http://localhost:5173`. Set `VITE_API_URL` to the backend API base URL when a proxy is not configured.

### Docker

```powershell
docker compose up --build
```

## Validation

```powershell
cd backend
python -m pytest -q
python manage.py check

cd ..\frontend
npm run build
```

The tests include Django health/route compatibility, model evaluation, and urban-intelligence edge cases. Database-dependent integration checks require the configured PostgreSQL service.

## API overview

The main API is versioned at `/api/v1`. Representative endpoints include:

- `GET /health`
- `GET /incidents` and `POST /incidents`
- `GET /incidents/{incident_id}`
- `GET /maps/incidents`
- `GET /dashboard/summary`
- `GET /analytics/summary` and `/analytics/heatmap`
- Prediction endpoints for classification, duplicates, risk, and anomaly analysis

Check `backend/config/urls.py` and app URL modules for the current route inventory. Location filters validate latitude, longitude, and radius; incident pagination is capped to keep responses bounded.

## Additional guides

- [Local verification checklist](docs/LOCAL_CHECKLIST.md)
- [Responsible civic data use](docs/RESPONSIBLE_DATA.md)
- [API smoke tests](docs/API_SMOKE_TESTS.md)
- [Frontend troubleshooting](docs/FRONTEND_TROUBLESHOOTING.md)
- [Contributing](docs/CONTRIBUTING.md)
- [Accessibility](docs/ACCESSIBILITY.md)
- [Security model](docs/SECURITY_MODEL.md)
- [Deployment checklist](docs/DEPLOYMENT_CHECKLIST.md)
- [PostgreSQL/PostGIS setup](backend/docs/postgresql_postgis_setup.md)
- [Classifier evaluation](backend/docs/model_evaluation.md)

## Project status

JanSetu is an evolving prototype for demonstration, learning, and continued development. Before production use, connect validated and governed data sources, review security and retention controls, verify accessibility, and evaluate model behavior on representative real incidents.

<div align="center">

### See, Sense, Stay Ahead

Built for clearer city understanding and more responsible civic participation.

</div>

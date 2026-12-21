<div align="center">

# 🌉 JanSetu

### See, Sense, Stay Ahead

An AI-assisted urban intelligence platform for exploring civic incidents, understanding city patterns, and helping communities make informed decisions.

[![React 19](https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB)](https://react.dev/) [![TypeScript 5.7](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white)](https://www.typescriptlang.org/) [![Vite 6](https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=FFD62E)](https://vite.dev/) [![TanStack Query](https://img.shields.io/badge/TanStack_Query-FF4154?style=flat-square&logo=reactquery&logoColor=white)](https://tanstack.com/query/)

[![Django 5.1](https://img.shields.io/badge/Django-092E20?style=flat-square&logo=django&logoColor=white)](https://www.djangoproject.com/) [![Django REST Framework](https://img.shields.io/badge/Django_REST_Framework-A30000?style=flat-square&logo=django&logoColor=white)](https://www.django-rest-framework.org/) [![Python 3.12](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/) [![scikit--learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)

[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)](https://www.postgresql.org/) [![Leaflet](https://img.shields.io/badge/Leaflet-199900?style=flat-square&logo=leaflet&logoColor=white)](https://leafletjs.com/) [![Vercel](https://img.shields.io/badge/Vercel-000000?style=flat-square&logo=vercel&logoColor=white)](https://vercel.com/)

🌐 **Live app:** [jansetu-india.vercel.app](https://jansetu-india.vercel.app)

**[Overview](#-overview) · [Features](#-what-you-can-do) · [Architecture](#-architecture) · [Quick Start](#-run-locally) · [API](#-api-overview) · [Technology](#-technology) · [Documentation](#-further-documentation)**

</div>

---

## 🌉 Overview

JanSetu brings civic issue reporting and city-level insights together in one place. Residents can explore incidents on an interactive map, review trends, and get context from analytics and explainable risk indicators. The interface supports English and Hindi, with a language switcher built into the app.

The project is designed as a community-facing decision-support tool. It does not replace official emergency services, municipal channels, or verified government notices.

## ✨ What you can do

- 🗺️ **Explore incidents:** Browse civic reports on an interactive map and inspect their location, category, status, and available details.
- 📊 **Understand city patterns:** Review dashboard summaries, category breakdowns, trends, and heatmap-style views.
- 🧠 **Get decision support:** Use TF-IDF and Logistic Regression classification, duplicate candidates based on text/location/time, explainable risk summaries, and anomaly signals to add context to reports.
- 🌐 **Switch languages:** Use the English/Hindi interface option.
- 📱 **Use a responsive interface:** Navigate the core experience across desktop and mobile-sized screens.

## 🧱 Architecture

```text
┌─────────────────────────────┐       HTTP / JSON       ┌──────────────────────────────┐
│ React + TypeScript + Vite   │  ────────────────────▶  │ Django REST API               │
│ Leaflet maps                │  ◀────────────────────  │ Analytics and prediction APIs  │
└─────────────────────────────┘                         └──────────────┬───────────────┘
                                                                       │
                                                        ┌──────────────▼───────────────┐
                                                        │ PostgreSQL                   │
                                                        │ Qdrant (optional vector store)│
                                                        └──────────────────────────────┘
```

### 🧰 Technology

| Area | Technologies |
| --- | --- |
| Frontend | React 19, TypeScript, Vite, React Query, Leaflet |
| Backend | Python, Django, Django REST Framework |
| Intelligence | scikit-learn, TF-IDF, Logistic Regression, Isolation Forest |
| Primary data store | PostgreSQL |
| Spatial support | Optional PostGIS/GeoDjango configuration |
| Vector service | Qdrant (optional service in the local Compose setup) |
| Hosting | Vercel frontend; Django API deployment configured separately |

## 🚀 Run locally

### Prerequisites

- Node.js and npm
- Python 3.12 recommended
- PostgreSQL
- Git
- Docker Compose is optional for starting the repository's PostgreSQL and Qdrant services

### 1. Get the project

```bash
git clone https://github.com/rohinichaudhary11/JanSetu.git
cd JanSetu
```

### 2. Configure the backend

Create a root `.env` file based on `.env.example`. Set the PostgreSQL connection details for your local database. If you use the included Docker Compose services, use the matching values below:

```dotenv
DB_NAME=civora
DB_USER=civora
DB_PASSWORD=civora_dev
DB_HOST=127.0.0.1
DB_PORT=5432
```

Install the Python dependencies and start Django from the `backend` directory:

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

The API will be available at `http://127.0.0.1:8001`. Keep this terminal running while using the frontend.

### 3. Start the frontend

In a second terminal, from the project root:

```bash
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite (typically `http://localhost:5173`).

### 🐳 Optional: start supporting services with Docker Compose

From the project root, run:

```bash
docker compose up -d
```

This Compose configuration starts PostgreSQL and Qdrant; it does **not** start the Django API or Vite frontend. Run those separately using the steps above. To stop the services, run `docker compose down`.

## 🔌 API overview

The Django API exposes endpoints for application health, incidents, maps, dashboard and analytics summaries, and prediction helpers. Representative routes include:

- `GET /api/v1/health/` — service health
- `GET /api/v1/incidents/` — incident collection
- `GET /api/v1/maps/incidents/` — map-ready incident data
- `GET /api/v1/dashboard/summary/` — dashboard summary
- `GET /api/v1/analytics/summary/` and `GET /api/v1/analytics/heatmap/` — analytics data
- Prediction routes for classification, duplicate matching, risk, and anomaly signals

Check the backend URL configuration for the current route definitions and request parameters.

## 🛡️ Data and model notes

- Records carry an `is_synthetic` flag where applicable. Dashboard analytics indicate whether records are simulated or include persisted non-synthetic records; persisted does not mean independently verified or an official observation.
- The risk score is a deterministic, explainable baseline using severity, rainfall, and recurrence—not XGBoost, a forecast, or a calibrated probability. XGBoost is not a project dependency, and the repository does not include a validated, labelled risk-training dataset.
- Classification and anomaly outputs are decision-support signals, not official alerts or evidence of an individual's conduct. Confirm reports through appropriate civic processes before acting.
- Configured third-party feeds are not assumed to be live. No public authority feed is claimed unless a connector is configured and provenance is recorded.
- Use official local channels to verify urgent information. JanSetu does not replace emergency or public-service channels.

## ✅ Validation and development

Useful backend checks from the `backend` directory:

```bash
python manage.py check
python manage.py test
```

Frontend scripts from the `frontend` directory:

```bash
npm run lint
npm run build
```

Use the project lockfile (`npm ci`) to install the frontend dependencies reproducibly.

## 📚 Further documentation

- [Local verification checklist](docs/LOCAL_CHECKLIST.md)
- [Responsible civic data use](docs/RESPONSIBLE_DATA.md)
- [API smoke tests](docs/API_SMOKE_TESTS.md)
- [Frontend troubleshooting](docs/FRONTEND_TROUBLESHOOTING.md)
- [Contributing guide](docs/CONTRIBUTING.md)
- [Accessibility guide](docs/ACCESSIBILITY.md)
- [Security model](docs/SECURITY_MODEL.md)
- [Deployment checklist](docs/DEPLOYMENT_CHECKLIST.md)
- [PostgreSQL and PostGIS setup](backend/docs/postgresql_postgis_setup.md)
- [Classifier evaluation](backend/docs/model_evaluation.md)

## 📁 Project layout

```text
JanSetu/
├── backend/          # Django API, analytics, and prediction services
├── frontend/         # React + TypeScript application
├── docker-compose.yml# Local PostgreSQL and Qdrant services
├── .env.example      # Example environment configuration
└── README.md         # Project guide
```

## 🤝 Contributing

1. Create a focused branch for your change.
2. Keep changes small and document any new configuration or API behavior.
3. Run the relevant checks for the part of the project you changed.
4. Open a pull request with a clear summary and verification notes.

## 📄 License

See the repository's license file for applicable terms.

## 📌 Project status

JanSetu is an evolving civic information prototype for demonstration, learning, and continued development. Production use requires validated and governed data sources, reviewed security and retention controls, accessibility verification, and evaluation of model behavior on representative real incidents.

## 🔗 Links

- 🌐 [Live application](https://jansetu-india.vercel.app)
- 💻 [GitHub repository](https://github.com/rohinichaudhary11/JanSetu)

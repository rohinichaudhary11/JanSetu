# Local verification checklist

Use this checklist before sharing a JanSetu demo.

- [ ] Install frontend dependencies and confirm the Vite development server starts.
- [ ] Create the backend environment and install `backend/requirements.txt`.
- [ ] Run `python manage.py check` with the intended environment variables.
- [ ] Confirm the API health endpoint responds before testing frontend flows.
- [ ] Run `npm run build` from `frontend`.
- [ ] Run `python -m pytest -q` from `backend` when the test environment is ready.
- [ ] Use seeded or synthetic civic records in screenshots and examples.

If PostgreSQL/PostGIS or optional intelligence services are unavailable locally, note that limitation in the test report.

## Running a single backend test file

Each test module configures Django itself, so a file can be run on its own:

```powershell
cd backend
python -m pytest -q tests/test_analytics.py
```

The document-extraction and model-evaluation tests need the pinned versions from `requirements.txt` (PyMuPDF, scikit-learn 1.6.x). Install those before treating a failure in `test_knowledge.py` or `test_model_evaluation.py` as a regression.

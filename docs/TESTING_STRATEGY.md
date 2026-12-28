# Testing strategy

Testing should follow the risk of the change:

1. Run the frontend production build for TypeScript and bundling regressions.
2. Run Django compatibility and model-evaluation tests for backend changes.
3. Use the API smoke tests for endpoint, authentication, and persistence changes.
4. Manually verify public exploration, reporting, and mobile navigation for UI changes.

Prefer deterministic fixtures and avoid relying on live third-party services in automated tests.

## What backend tests should mock

- Patch `Incident.objects`, `Complaint.objects` and similar managers at the module that imports them, so tests run without PostgreSQL.
- Patch the vector store (`services.rag.vector_store`) rather than starting Qdrant; the TF-IDF fallback is the default path under test.
- Keep one assertion focus per test and name the test after the behaviour, for example `test_stored_photograph_extension_follows_content_type`.
- Security-relevant behaviour (upload handling, CSV export, error envelopes) should have a regression test when it changes.

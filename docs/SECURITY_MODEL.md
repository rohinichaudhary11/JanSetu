# Security model

JanSetu separates public exploration from authenticated participation and role-aware operations.

- Keep session cookies secure and send CSRF protection on state-changing requests.
- Validate all user-controlled text, coordinates, timestamps, and enumerated values at the API boundary.
- Treat uploaded evidence as untrusted input and apply explicit size/type limits.
- Log security-relevant events without logging passwords, tokens, or private report details.
- Review production environment variables before every deployment.
# Runtime hardening

The API emits a bounded request identifier and response-time header on every
response. Production deployments should set `ENVIRONMENT=production`, use a
random `DJANGO_SECRET_KEY`, enable `COOKIE_SECURE=true`, and provide explicit
`DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and `CORS_ALLOWED_ORIGINS` values.
The development defaults are intended only for local use.

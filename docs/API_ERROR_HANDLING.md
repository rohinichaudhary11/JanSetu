# API error handling

Every API response includes `X-Request-ID` and `X-Response-Time-ms` headers. Send an
`X-Request-ID` value when tracing a request across a client and the API; the server
limits this value to 128 characters.

Structured errors use this shape:

```json
{
  "detail": "A human-readable message",
  "error": {
    "code": "REQUEST_ERROR",
    "message": "A human-readable message",
    "details": {},
    "request_id": "trace-id"
  }
}
```

The API uses ordinary HTTP status codes so clients can respond predictably:

- `2xx` means the operation completed.
- `400` means the submitted data needs correction; show field-level feedback when available.
- `401` or `403` means the user must authenticate or lacks permission.
- `404` means the requested resource is not available.
- `429` and `5xx` should produce a retry-friendly message without exposing server details.

Do not display raw tracebacks or database errors to citizens.

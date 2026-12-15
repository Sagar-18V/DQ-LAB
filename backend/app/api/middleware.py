import json
import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware

from app.models import UserAudit

log = logging.getLogger("audit")

# the audit list and health are not logged, so the UI polling doesn't flood the table
SKIP_PREFIXES = ("/v2/audit", "/v2/health")
SECRET_KEYS = {
    "password", "token", "access_token", "credentials",
    "secret", "secret_key", "access_key",
}


def redact(value):
    if isinstance(value, dict):
        return {
            k: "***" if k.lower() in SECRET_KEYS else redact(v)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        path = request.url.path
        if (
            not path.startswith("/v2")
            or path.startswith(SKIP_PREFIXES)
            or request.method == "OPTIONS"
        ):
            return await call_next(request)

        body = None
        raw = await request.body()
        if raw:
            try:
                body = json.dumps(redact(json.loads(raw)))[:2000]
            except ValueError:
                body = "<non-json body>"

        started = time.perf_counter()
        status = 500  # stays 500 if the endpoint raises
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            try:
                await UserAudit.create(
                    email=request.headers.get("x-user-email", "anonymous"),
                    api=path,
                    method=request.method,
                    query_string=request.url.query or None,
                    input=body,
                    status_code=status,
                    duration_ms=int((time.perf_counter() - started) * 1000),
                )
            except Exception:
                log.exception("audit write failed")  # never break the request

"""Optional single-owner cloud access. Configure HTTPS at the hosting edge."""
import base64
import binascii
import os
import secrets
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.responses import JSONResponse


def cloud_enabled():
    return os.getenv("CLOUD_MODE", "").lower() == "true"


def validate_cloud_config():
    if not cloud_enabled():
        return
    password = os.getenv("CLOUD_PASSWORD", "")
    origin = os.getenv("PUBLIC_ORIGIN", "").rstrip("/")
    parsed = urlsplit(origin)
    if len(password) < 16 or parsed.scheme != "https" or not parsed.netloc or parsed.path or parsed.query or parsed.fragment:
        raise RuntimeError("Cloud mode requires CLOUD_PASSWORD (16+ characters) and PUBLIC_ORIGIN (HTTPS origin).")


def equal(a, b):
    return secrets.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def authorized(header):
    try:
        scheme, value = header.split(" ", 1)
        if scheme.lower() != "basic":
            return False
        decoded = base64.b64decode(value, validate=True).decode("utf-8")
        user, password = decoded.split(":", 1)
        return equal(user, os.getenv("CLOUD_USERNAME", "owner")) & equal(password, os.getenv("CLOUD_PASSWORD", ""))
    except (ValueError, UnicodeError, binascii.Error):
        return False


async def cloud_guard(request: Request, call_next):
    if not cloud_enabled() or request.url.path == "/health":
        return await call_next(request)
    if not authorized(request.headers.get("authorization", "")):
        return JSONResponse({"detail": "Authentication required"}, status_code=401,
                            headers={"WWW-Authenticate": 'Basic realm="Job Hunt Workspace", charset="UTF-8"'})
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        origin = request.headers.get("origin")
        if (origin and origin.rstrip("/") != os.getenv("PUBLIC_ORIGIN", "").rstrip("/")) or request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"detail": "Cross-origin request rejected"}, status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response

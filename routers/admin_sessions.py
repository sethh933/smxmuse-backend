"""Seven-day news sessions shared across Azure workers and restarts."""
import hmac
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from sqlalchemy import text

from db import ADMIN_REFRESH_TOKEN, FRONTEND_ORIGINS, engine
from routers.admin import _require_admin_token

COOKIE = "__Host-smxmuse-news"
TTL = 7 * 24 * 60 * 60


def require_browser(request: Request, response: Response):
    origin = request.headers.get("origin")
    # Same-origin GETs through the local Vite proxy can omit Origin.
    local_get = (
        origin is None and request.method == "GET"
        and request.headers.get("sec-fetch-site") == "same-origin"
        and request.url.hostname in {"localhost", "127.0.0.1"}
    )
    trusted = origin in FRONTEND_ORIGINS and origin not in {"*", "null"}
    if request.url.hostname not in {"localhost", "127.0.0.1"}:
        trusted = trusted and origin.startswith("https://")
    if not (trusted or local_get) or request.headers.get("x-news-admin") != "1":
        raise HTTPException(403, "Untrusted admin request.")
    response.headers["Cache-Control"] = "no-store"


router = APIRouter(prefix="/api/admin/session", dependencies=[Depends(require_browser)])


def _digest(value: str) -> bytes:
    # Changing the server credential also invalidates outstanding sessions.
    if not ADMIN_REFRESH_TOKEN:
        raise HTTPException(503, "Admin login unavailable.")
    return hmac.digest(ADMIN_REFRESH_TOKEN.encode(), value.encode(), "sha256")


def _set_cookie(response: Response, value: str, seconds: int):
    # Python 3.12's cookie helper lacks the Partitioned attribute.
    response.headers.append(
        "Set-Cookie",
        f"{COOKIE}={value}; Path=/; Max-Age={seconds}; Secure; HttpOnly; SameSite=None; Partitioned",
    )


def _revoke(conn, request: Request):
    old = request.cookies.get(COOKIE)
    if old:
        conn.execute(text("DELETE FROM dbo.NewsAdminSessions WHERE Digest = :digest"),
                     {"digest": _digest(old)})


@router.post("")
def login(request: Request, response: Response, x_admin_token: str | None = Header(None)):
    _require_admin_token(x_admin_token)
    value = secrets.token_urlsafe(32)
    with engine.begin() as conn:
        conn.execute(text("""
            IF OBJECT_ID('dbo.NewsAdminSessions', 'U') IS NULL
                CREATE TABLE dbo.NewsAdminSessions (
                    Digest binary(32) NOT NULL PRIMARY KEY,
                    ExpiresAt datetime2 NOT NULL
                )
        """))
        _revoke(conn, request)
        conn.execute(text("DELETE FROM dbo.NewsAdminSessions WHERE ExpiresAt <= SYSUTCDATETIME()"))
        conn.execute(text("""
            INSERT INTO dbo.NewsAdminSessions (Digest, ExpiresAt)
            VALUES (:digest, DATEADD(second, :ttl, SYSUTCDATETIME()))
        """), {"digest": _digest(value), "ttl": TTL})
    _set_cookie(response, value, TTL)
    return {"authenticated": True}


def require_session(request: Request, _browser=Depends(require_browser)):
    value = request.cookies.get(COOKIE)
    if value:
        with engine.connect() as conn:
            if conn.execute(text("""
                SELECT 1 FROM dbo.NewsAdminSessions
                WHERE Digest = :digest AND ExpiresAt > SYSUTCDATETIME()
            """), {"digest": _digest(value)}).scalar():
                return
    raise HTTPException(401, "Sign in to manage news.", headers={"Cache-Control": "no-store"})


@router.get("", dependencies=[Depends(require_session)])
def status():
    return {"authenticated": True}


@router.delete("")
def logout(request: Request, response: Response):
    if request.cookies.get(COOKIE):
        with engine.begin() as conn:
            _revoke(conn, request)
    _set_cookie(response, "", 0)
    return {"authenticated": False}

"""Lightweight Vercel FastAPI service for EPINO AI Login + Supabase History Sync.

Local AI inference (UNICON 2.0), file access, and media processing run strictly
on the desktop client (127.0.0.1:8742). This cloud service only handles optional
Supabase authentication and cloud history synchronization over HTTPS.
"""
import os
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
from pydantic import BaseModel, Field

app = FastAPI(title="EPINO AI — Cloud Auth & History API", version="0.1.0")

_cors_raw = os.environ.get(
    "EPINO_CORS_ORIGINS",
    "http://localhost:1420,http://127.0.0.1:1420,tauri://localhost",
)
_cors_origins = [o.strip() for o in _cors_raw.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _envelope(data: Any = None, status: str = "success", error: dict | None = None) -> dict[str, Any]:
    return {"model": "unicon-2.0", "status": status, "data": data, "error": error}


def _supabase_cfg() -> tuple[str, str]:
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    anon = os.environ.get("SUPABASE_ANON_KEY", "").strip()
    if not url or not anon:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "CLOUD_SYNC_FAILED",
                "user_message": "Supabase environment variables are not configured on Vercel.",
                "remediation": "Set SUPABASE_URL and SUPABASE_ANON_KEY in Vercel Project Settings -> Environment Variables.",
                "retryable": False,
            },
        )
    return url, anon


def _bearer_token(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=401,
            detail={
                "code": "PERMISSION_DENIED",
                "user_message": "Authentication token is required.",
                "remediation": "Sign in with your EPINO AI account first.",
                "retryable": False,
            },
        )
    return authorization.split(" ", 1)[1].strip()


@app.exception_handler(HTTPException)
async def http_exc_handler(_req: Request, exc: HTTPException) -> JSONResponse:
    err = (
        exc.detail
        if isinstance(exc.detail, dict)
        else {
            "code": "CLOUD_SYNC_FAILED",
            "user_message": str(exc.detail),
            "remediation": "Check request parameters and Supabase configuration.",
            "retryable": False,
        }
    )
    return JSONResponse(status_code=exc.status_code, content=_envelope(status="error", error=err))


class AuthCredentials(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=6, max_length=256)
    display_name: str | None = None


class HistorySyncRequest(BaseModel):
    tasks: list[dict[str, Any]] = Field(default_factory=list)
    conversations: list[dict[str, Any]] = Field(default_factory=list)
    settings: dict[str, Any] | None = None


@app.get("/v1/status")
async def get_status() -> dict[str, Any]:
    configured = bool(os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_ANON_KEY"))
    return _envelope(
        {
            "backend_connected": True,
            "local_ai_ready": False,
            "local_ai_label": "Desktop App Required",
            "cloud_optional_configured": configured,
            "cloud_label": "Supabase Ready" if configured else "Configure Supabase Env",
            "storage_used_gb": 0.0,
            "storage_quota_gb": 1.0,
            "internet_connected": True,
            "missing_artifacts": [
                "Cloud web deployment handles Login & History sync only; run the EPINO AI desktop app for local UNICON 2.0 inference."
            ],
        }
    )


@app.get("/v1/models")
async def get_models() -> dict[str, Any]:
    return _envelope(
        {
            "model": "unicon-2.0",
            "status": "unavailable",
            "available_offline": False,
            "loaded": False,
            "runtime": None,
            "model_path": "models/unicon-2.0/",
            "missing_artifacts": [
                "UNICON 2.0 runs locally in the EPINO AI desktop app, not on Vercel serverless."
            ],
            "memory_mb": None,
            "disk_gb": 0.0,
            "error": None,
        }
    )


@app.get("/v1/tasks")
async def get_tasks(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    if not authorization:
        return _envelope([])
    return await get_cloud_tasks(authorization=authorization)


@app.get("/v1/folders")
async def get_folders() -> dict[str, Any]:
    return _envelope([])


@app.get("/v1/communication/accounts")
async def get_comm_accounts() -> dict[str, Any]:
    return _envelope([])


@app.get("/v1/settings")
async def get_settings() -> dict[str, Any]:
    return _envelope(
        {
            "theme": "dark",
            "model_dir": "models/unicon-2.0/",
            "local_data_dir": "/tmp/epino_local_data/",
            "auto_index_authorized_folders": False,
            "privacy_redact_logs": True,
            "cloud_backup_enabled": True,
        }
    )


@app.post("/v1/auth/signup")
async def auth_signup(req: AuthCredentials) -> dict[str, Any]:
    url, anon = _supabase_cfg()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"{url}/auth/v1/signup",
            headers={"apikey": anon, "Content-Type": "application/json"},
            json={
                "email": req.email,
                "password": req.password,
                "data": {"display_name": req.display_name or req.email.split("@")[0]},
            },
        )
    data = resp.json()
    if resp.status_code >= 400:
        raise HTTPException(
            status_code=resp.status_code,
            detail={
                "code": "CLOUD_SYNC_FAILED",
                "user_message": data.get("msg") or data.get("error_description") or "Sign up failed.",
                "remediation": "Verify email format and Supabase Auth settings.",
                "retryable": False,
            },
        )
    user = data.get("user") or {}
    return _envelope(
        {
            "user_id": user.get("id"),
            "email": user.get("email") or req.email,
            "access_token": data.get("access_token"),
            "confirmation_required": data.get("access_token") is None,
        }
    )


@app.post("/v1/auth/login")
async def auth_login(req: AuthCredentials) -> dict[str, Any]:
    url, anon = _supabase_cfg()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"{url}/auth/v1/token?grant_type=password",
            headers={"apikey": anon, "Content-Type": "application/json"},
            json={"email": req.email, "password": req.password},
        )
    data = resp.json()
    if resp.status_code >= 400:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "PERMISSION_DENIED",
                "user_message": data.get("error_description") or data.get("msg") or "Invalid email or password.",
                "remediation": "Verify your credentials and confirm your email if required.",
                "retryable": False,
            },
        )
    user = data.get("user") or {}
    return _envelope(
        {
            "user_id": user.get("id"),
            "email": user.get("email") or req.email,
            "access_token": data.get("access_token"),
            "refresh_token": data.get("refresh_token"),
        }
    )


@app.post("/v1/auth/logout")
async def auth_logout(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    token = _bearer_token(authorization)
    url, anon = _supabase_cfg()
    async with httpx.AsyncClient(timeout=15.0) as client:
        await client.post(
            f"{url}/auth/v1/logout",
            headers={"apikey": anon, "Authorization": f"Bearer {token}"},
        )
    return _envelope({"signed_out": True})


@app.get("/v1/auth/me")
async def auth_me(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    token = _bearer_token(authorization)
    url, anon = _supabase_cfg()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{url}/auth/v1/user",
            headers={"apikey": anon, "Authorization": f"Bearer {token}"},
        )
    if resp.status_code >= 400:
        raise HTTPException(status_code=401, detail="Session expired or invalid.")
    user = resp.json()
    return _envelope({"user_id": user.get("id"), "email": user.get("email")})


@app.post("/v1/history/sync")
async def sync_history(
    req: HistorySyncRequest,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    token = _bearer_token(authorization)
    url, anon = _supabase_cfg()
    headers = {
        "apikey": anon,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates,return=representation",
    }
    async with httpx.AsyncClient(timeout=20.0) as client:
        user_resp = await client.get(
            f"{url}/auth/v1/user",
            headers={"apikey": anon, "Authorization": f"Bearer {token}"},
        )
        if user_resp.status_code >= 400:
            raise HTTPException(status_code=401, detail="Invalid or expired Supabase token.")
        user_id = user_resp.json()["id"]

        if req.tasks:
            task_rows = [
                {
                    "id": t["id"],
                    "user_id": user_id,
                    "user_request": t["user_request"],
                    "description": t["description"],
                    "status": t["status"],
                    "tools_used": t.get("tools_used", []),
                    "output_location": t.get("output_location"),
                    "error_detail": t.get("error_detail"),
                    "created_at": t["created_at"],
                    "updated_at": t["updated_at"],
                }
                for t in req.tasks
            ]
            r = await client.post(
                f"{url}/rest/v1/epino_task_history?on_conflict=user_id,id",
                headers=headers,
                json=task_rows,
            )
            if r.status_code >= 400:
                raise HTTPException(status_code=502, detail=f"Supabase task sync failed: {r.text}")

        if req.conversations:
            conv_rows = [
                {
                    "id": c["id"],
                    "user_id": user_id,
                    "session_id": c.get("session_id", "default"),
                    "role": c["role"],
                    "content": c["content"],
                    "created_at": c["created_at"],
                }
                for c in req.conversations
            ]
            r = await client.post(
                f"{url}/rest/v1/epino_conversations?on_conflict=user_id,id",
                headers=headers,
                json=conv_rows,
            )
            if r.status_code >= 400:
                raise HTTPException(status_code=502, detail=f"Supabase conversation sync failed: {r.text}")

        tasks_get = await client.get(
            f"{url}/rest/v1/epino_task_history?select=*&order=created_at.desc&limit=100",
            headers={"apikey": anon, "Authorization": f"Bearer {token}"},
        )
        conv_get = await client.get(
            f"{url}/rest/v1/epino_conversations?select=*&order=created_at.asc&limit=200",
            headers={"apikey": anon, "Authorization": f"Bearer {token}"},
        )

    return _envelope(
        {
            "user_id": user_id,
            "synced_tasks": len(req.tasks),
            "synced_conversations": len(req.conversations),
            "tasks": tasks_get.json() if tasks_get.status_code < 400 else [],
            "conversations": conv_get.json() if conv_get.status_code < 400 else [],
        }
    )


@app.get("/v1/history/tasks")
async def get_cloud_tasks(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    token = _bearer_token(authorization)
    url, anon = _supabase_cfg()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{url}/rest/v1/epino_task_history?select=*&order=created_at.desc&limit=100",
            headers={"apikey": anon, "Authorization": f"Bearer {token}"},
        )
    if resp.status_code >= 400:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return _envelope(resp.json())


@app.get("/v1/history/conversations")
async def get_cloud_conversations(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    token = _bearer_token(authorization)
    url, anon = _supabase_cfg()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{url}/rest/v1/epino_conversations?select=*&order=created_at.asc&limit=200",
            headers={"apikey": anon, "Authorization": f"Bearer {token}"},
        )
    if resp.status_code >= 400:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return _envelope(resp.json())

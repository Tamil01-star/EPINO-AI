from datetime import datetime, timezone
import json
import os
from typing import Any
import httpx
import keyring

from app.core.config import settings
from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db

KEYCHAIN_SERVICE = "ai.epino.desktop"


def _kc_get(key: str) -> str | None:
    try:
        return keyring.get_password(KEYCHAIN_SERVICE, key)
    except Exception:
        return None


def _kc_set(key: str, value: str) -> None:
    keyring.set_password(KEYCHAIN_SERVICE, key, value)


def _kc_del(key: str) -> None:
    try:
        keyring.delete_password(KEYCHAIN_SERVICE, key)
    except Exception:
        return


def _resolve_cloud_endpoint() -> tuple[str, str, str]:
    cloud_url = (settings.cloud_api_url or _kc_get("cloud_api_url") or "").strip().rstrip("/")
    supa_url = (
        settings.supabase_url or os.environ.get("SUPABASE_URL", "") or _kc_get("supabase_url") or ""
    ).strip().rstrip("/")
    supa_anon = (
        settings.supabase_anon_key
        or os.environ.get("SUPABASE_ANON_KEY", "")
        or _kc_get("supabase_anon_key")
        or ""
    ).strip()
    return cloud_url, supa_url, supa_anon


def get_cloud_status() -> dict[str, Any]:
    """Optional Supabase / Neon PostgreSQL / Cloudflare R2 status (never required for local AI)."""
    cloud_url, supa_url, supa_anon = _resolve_cloud_endpoint()
    neon_configured = bool(_kc_get("neon_database_url"))
    r2_configured = bool(_kc_get("r2_access_key_id") and _kc_get("r2_secret_access_key"))
    supabase_configured = bool(cloud_url or (supa_url and supa_anon))
    signed_in_email = _kc_get("supabase_user_email")

    return {
        "optional": True,
        "neon_configured": neon_configured,
        "r2_configured": r2_configured,
        "supabase_configured": supabase_configured,
        "signed_in_email": signed_in_email,
        "configured": neon_configured or r2_configured or bool(signed_in_email),
    }


def get_auth_session() -> dict[str, Any]:
    cloud_url, supa_url, supa_anon = _resolve_cloud_endpoint()
    token = _kc_get("supabase_access_token")
    email = _kc_get("supabase_user_email")
    return {
        "authenticated": bool(token and email),
        "email": email,
        "cloud_configured": bool(cloud_url or (supa_url and supa_anon)),
    }


async def auth_signup(email: str, password: str, display_name: str | None = None) -> dict[str, Any]:
    cloud_url, supa_url, supa_anon = _resolve_cloud_endpoint()
    if not cloud_url and not (supa_url and supa_anon):
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.API_CONNECTION_FAILED,
                user_message="Supabase / Vercel Cloud URL is not configured.",
                remediation="Save 'supabase_url' + 'supabase_anon_key' or 'cloud_api_url' in Cloud Storage.",
                retryable=False,
            ),
            status_code=400,
        )
    async with httpx.AsyncClient(timeout=15.0) as client:
        if cloud_url:
            resp = await client.post(
                f"{cloud_url}/v1/auth/signup",
                json={"email": email, "password": password, "display_name": display_name},
            )
            body = resp.json()
            if resp.status_code >= 400:
                err = body.get("error") or {}
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.API_CONNECTION_FAILED,
                        user_message=err.get("user_message") or "Cloud sign up failed.",
                        remediation=err.get("remediation") or "Check credentials and Supabase config.",
                        retryable=False,
                    ),
                    status_code=resp.status_code,
                )
            data = body.get("data", {})
        else:
            resp = await client.post(
                f"{supa_url}/auth/v1/signup",
                headers={"apikey": supa_anon, "Content-Type": "application/json"},
                json={"email": email, "password": password, "data": {"display_name": display_name or email.split("@")[0]}},
            )
            raw = resp.json()
            if resp.status_code >= 400:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.API_CONNECTION_FAILED,
                        user_message=raw.get("msg") or raw.get("error_description") or "Sign up failed.",
                        remediation="Check email format and Supabase Auth configuration.",
                        retryable=False,
                    ),
                    status_code=resp.status_code,
                )
            data = {
                "user_id": (raw.get("user") or {}).get("id"),
                "email": (raw.get("user") or {}).get("email") or email,
                "access_token": raw.get("access_token"),
                "confirmation_required": raw.get("access_token") is None,
            }

    if data.get("access_token"):
        _kc_set("supabase_access_token", str(data["access_token"]))
        _kc_set("supabase_user_email", str(data.get("email") or email))
    return {
        "authenticated": bool(data.get("access_token")),
        "email": data.get("email") or email,
        "confirmation_required": bool(data.get("confirmation_required")),
    }


async def auth_login(email: str, password: str) -> dict[str, Any]:
    cloud_url, supa_url, supa_anon = _resolve_cloud_endpoint()
    if not cloud_url and not (supa_url and supa_anon):
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.API_CONNECTION_FAILED,
                user_message="Supabase / Vercel Cloud URL is not configured.",
                remediation="Save 'supabase_url' + 'supabase_anon_key' or 'cloud_api_url' in Cloud Storage.",
                retryable=False,
            ),
            status_code=400,
        )
    async with httpx.AsyncClient(timeout=15.0) as client:
        if cloud_url:
            resp = await client.post(
                f"{cloud_url}/v1/auth/login",
                json={"email": email, "password": password},
            )
            body = resp.json()
            if resp.status_code >= 400:
                err = body.get("error") or {}
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.FILE_ACCESS_DENIED,
                        user_message=err.get("user_message") or "Invalid login credentials.",
                        remediation=err.get("remediation") or "Check your email/password.",
                        retryable=False,
                    ),
                    status_code=resp.status_code,
                )
            data = body.get("data", {})
        else:
            resp = await client.post(
                f"{supa_url}/auth/v1/token?grant_type=password",
                headers={"apikey": supa_anon, "Content-Type": "application/json"},
                json={"email": email, "password": password},
            )
            raw = resp.json()
            if resp.status_code >= 400:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.FILE_ACCESS_DENIED,
                        user_message=raw.get("error_description") or raw.get("msg") or "Invalid email or password.",
                        remediation="Verify credentials and email confirmation.",
                        retryable=False,
                    ),
                    status_code=401,
                )
            data = {
                "email": (raw.get("user") or {}).get("email") or email,
                "access_token": raw.get("access_token"),
            }

    token = data.get("access_token")
    synced = None
    if token:
        _kc_set("supabase_access_token", str(token))
        _kc_set("supabase_user_email", str(data.get("email") or email))
        try:
            synced = await sync_history_with_cloud()
        except Exception:
            synced = None
    return {
        "authenticated": bool(token),
        "email": data.get("email") or email,
        "cloud_configured": True,
        "synced": synced,
    }


async def auth_logout() -> dict[str, Any]:
    cloud_url, supa_url, supa_anon = _resolve_cloud_endpoint()
    token = _kc_get("supabase_access_token")
    if token:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                if cloud_url:
                    await client.post(
                        f"{cloud_url}/v1/auth/logout",
                        headers={"Authorization": f"Bearer {token}"},
                    )
                elif supa_url and supa_anon:
                    await client.post(
                        f"{supa_url}/auth/v1/logout",
                        headers={"apikey": supa_anon, "Authorization": f"Bearer {token}"},
                    )
        except Exception:
            pass
    _kc_del("supabase_access_token")
    _kc_del("supabase_user_email")
    return {"authenticated": False, "email": None, "cloud_configured": bool(cloud_url or (supa_url and supa_anon))}


async def sync_history_with_cloud() -> dict[str, Any]:
    """Two-way sync of local SQLite Task History & Conversations with Vercel/Supabase."""
    cloud_url, supa_url, supa_anon = _resolve_cloud_endpoint()
    token = _kc_get("supabase_access_token")
    if not token:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message="Please sign in before syncing history to the cloud.",
                remediation="Sign in with your Supabase / EPINO AI account in Cloud Storage.",
                retryable=False,
            ),
            status_code=401,
        )

    local_tasks = db.list_tasks(limit=100)
    local_messages = db.list_messages("default")

    async with httpx.AsyncClient(timeout=20.0) as client:
        if cloud_url:
            resp = await client.post(
                f"{cloud_url}/v1/history/sync",
                headers={"Authorization": f"Bearer {token}"},
                json={"tasks": local_tasks, "conversations": local_messages},
            )
            body = resp.json()
            if resp.status_code >= 400:
                err = body.get("error") or {}
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.API_CONNECTION_FAILED,
                        user_message=err.get("user_message") or "Cloud history sync failed.",
                        remediation=err.get("remediation") or "Sign in again or check Supabase tables.",
                        retryable=True,
                    ),
                    status_code=resp.status_code,
                )
            data = body.get("data", {})
        elif supa_url and supa_anon:
            user_resp = await client.get(
                f"{supa_url}/auth/v1/user",
                headers={"apikey": supa_anon, "Authorization": f"Bearer {token}"},
            )
            if user_resp.status_code >= 400:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.FILE_ACCESS_DENIED,
                        user_message="Cloud session expired.",
                        remediation="Sign in again to refresh your Supabase token.",
                        retryable=False,
                    ),
                    status_code=401,
                )
            user_id = user_resp.json()["id"]
            headers = {
                "apikey": supa_anon,
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates,return=representation",
            }
            if local_tasks:
                task_rows = [{**t, "user_id": user_id} for t in local_tasks]
                r = await client.post(
                    f"{supa_url}/rest/v1/epino_task_history?on_conflict=user_id,id",
                    headers=headers,
                    json=task_rows,
                )
                if r.status_code >= 400:
                    raise EpinoAppException(
                        EpinoError(
                            code=EpinoErrorCode.API_CONNECTION_FAILED,
                            user_message="Supabase task sync failed.",
                            remediation=r.text[:300],
                            retryable=True,
                        ),
                        status_code=502,
                    )
            if local_messages:
                conv_rows = [{**m, "user_id": user_id} for m in local_messages]
                r = await client.post(
                    f"{supa_url}/rest/v1/epino_conversations?on_conflict=user_id,id",
                    headers=headers,
                    json=conv_rows,
                )
                if r.status_code >= 400:
                    raise EpinoAppException(
                        EpinoError(
                            code=EpinoErrorCode.API_CONNECTION_FAILED,
                            user_message="Supabase conversation sync failed.",
                            remediation=r.text[:300],
                            retryable=True,
                        ),
                        status_code=502,
                    )
            tasks_get = await client.get(
                f"{supa_url}/rest/v1/epino_task_history?select=*&order=created_at.desc&limit=100",
                headers={"apikey": supa_anon, "Authorization": f"Bearer {token}"},
            )
            conv_get = await client.get(
                f"{supa_url}/rest/v1/epino_conversations?select=*&order=created_at.asc&limit=200",
                headers={"apikey": supa_anon, "Authorization": f"Bearer {token}"},
            )
            data = {
                "synced_tasks": len(local_tasks),
                "synced_conversations": len(local_messages),
                "tasks": tasks_get.json() if tasks_get.status_code < 400 else [],
                "conversations": conv_get.json() if conv_get.status_code < 400 else [],
            }
        else:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.API_CONNECTION_FAILED,
                    user_message="Supabase / Vercel Cloud URL is not configured.",
                    remediation="Save 'supabase_url' + 'supabase_anon_key' or 'cloud_api_url' first.",
                    retryable=False,
                ),
                status_code=400,
            )

    for task in data.get("tasks", []):
        db.upsert_synced_task(task)
    for msg in data.get("conversations", []):
        db.upsert_synced_message(msg)

    return {
        "synced_tasks": len(data.get("tasks", local_tasks)),
        "synced_conversations": len(data.get("conversations", local_messages)),
    }


def backup_metadata_snapshot(bucket_name: str | None = None, endpoint_url: str | None = None) -> dict[str, Any]:
    """Explicit user-triggered backup of non-secret settings & task log to Neon PostgreSQL and/or Cloudflare R2."""
    current_settings = db.get_settings()
    if current_settings.get("cloud_backup_enabled") != "true":
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message="Optional cloud backup is disabled.",
                remediation="Enable 'Optional cloud backup sync' in Settings before backing up.",
                retryable=False,
            ),
            status_code=403,
        )

    status = get_cloud_status()
    if not status["configured"]:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.API_CONNECTION_FAILED,
                user_message="No Neon PostgreSQL or Cloudflare R2 credentials configured in OS keychain.",
                remediation="Store 'neon_database_url' or 'r2_access_key_id' / 'r2_secret_access_key' first.",
                retryable=False,
            ),
            status_code=400,
        )

    snapshot = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "settings": current_settings,
        "recent_tasks": db.list_tasks(limit=50),
    }
    payload_bytes = json.dumps(snapshot, indent=2).encode("utf-8")
    targets: list[str] = []

    if status["neon_configured"]:
        try:
            import psycopg

            dsn = keyring.get_password(KEYCHAIN_SERVICE, "neon_database_url")
            with psycopg.connect(dsn, sslmode="require") as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS epino_backup_snapshots (
                            id SERIAL PRIMARY KEY,
                            exported_at TEXT NOT NULL,
                            payload JSONB NOT NULL
                        )
                        """
                    )
                    cur.execute(
                        "INSERT INTO epino_backup_snapshots (exported_at, payload) VALUES (%s, %s::jsonb)",
                        (snapshot["exported_at"], payload_bytes.decode("utf-8")),
                    )
                conn.commit()
            targets.append("neon_postgresql")
        except Exception as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.API_CONNECTION_FAILED,
                    user_message="Neon PostgreSQL backup failed.",
                    remediation=str(exc),
                    retryable=True,
                ),
                status_code=502,
            ) from exc

    if status["r2_configured"]:
        try:
            import boto3

            access_key = keyring.get_password(KEYCHAIN_SERVICE, "r2_access_key_id")
            secret_key = keyring.get_password(KEYCHAIN_SERVICE, "r2_secret_access_key")
            r2_endpoint = endpoint_url or keyring.get_password(KEYCHAIN_SERVICE, "r2_endpoint_url")
            r2_bucket = bucket_name or keyring.get_password(KEYCHAIN_SERVICE, "r2_bucket_name")
            if not r2_endpoint or not r2_bucket:
                raise ValueError("Missing R2 endpoint URL or bucket name.")
            s3 = boto3.client(
                "s3",
                endpoint_url=r2_endpoint,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
            )
            key = f"epino-snapshots/{snapshot['exported_at'].replace(':', '-')}.json"
            s3.put_object(
                Bucket=r2_bucket,
                Key=key,
                Body=payload_bytes,
                ContentType="application/json",
            )
            targets.append(f"cloudflare_r2:{r2_bucket}/{key}")
        except Exception as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.API_CONNECTION_FAILED,
                    user_message="Cloudflare R2 backup failed.",
                    remediation=str(exc),
                    retryable=True,
                ),
                status_code=502,
            ) from exc

    return {"exported_at": snapshot["exported_at"], "targets": targets, "bytes": len(payload_bytes)}

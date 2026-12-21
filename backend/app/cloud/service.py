from datetime import datetime, timezone
import json
from typing import Any
import keyring

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db

KEYCHAIN_SERVICE = "ai.epino.desktop"


def get_cloud_status() -> dict[str, Any]:
    """Optional Neon PostgreSQL & Cloudflare R2 status (never required for local AI)."""
    try:
        neon_configured = bool(keyring.get_password(KEYCHAIN_SERVICE, "neon_database_url"))
        r2_configured = bool(
            keyring.get_password(KEYCHAIN_SERVICE, "r2_access_key_id")
            and keyring.get_password(KEYCHAIN_SERVICE, "r2_secret_access_key")
        )
    except Exception:
        neon_configured = False
        r2_configured = False

    return {
        "optional": True,
        "neon_configured": neon_configured,
        "r2_configured": r2_configured,
        "configured": neon_configured or r2_configured,
    }


def backup_metadata_snapshot(bucket_name: str | None = None, endpoint_url: str | None = None) -> dict[str, Any]:
    """Explicit user-triggered backup of non-secret settings & task log to Neon PostgreSQL and/or Cloudflare R2."""
    current_settings = db.get_settings()
    if current_settings.get("cloud_backup_enabled") != "true":
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.PERMISSION_DENIED,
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
                code=EpinoErrorCode.CLOUD_SYNC_FAILED,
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
                    code=EpinoErrorCode.CLOUD_SYNC_FAILED,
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
                    code=EpinoErrorCode.CLOUD_SYNC_FAILED,
                    user_message="Cloudflare R2 backup failed.",
                    remediation=str(exc),
                    retryable=True,
                ),
                status_code=502,
            ) from exc

    return {"exported_at": snapshot["exported_at"], "targets": targets, "bytes": len(payload_bytes)}

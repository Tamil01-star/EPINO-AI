from typing import Any
import keyring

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

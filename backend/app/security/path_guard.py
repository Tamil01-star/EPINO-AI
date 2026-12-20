from pathlib import Path

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db


def validate_authorized_path(
    target_path: str, require_write: bool = False, must_exist: bool = True
) -> Path:
    """Validates canonical path against SQLite authorized folder allowlist and blocks traversal."""
    raw = Path(target_path)
    if ".." in raw.parts:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message="Path traversal ('..') is not permitted.",
                remediation="Select a valid path inside an authorized folder.",
                retryable=False,
            ),
            status_code=403,
        )

    try:
        resolved = raw.resolve(strict=must_exist)
    except OSError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message=f"Target path cannot be accessed: {target_path}",
                remediation=str(exc),
                retryable=False,
            ),
            status_code=404,
        ) from exc

    folders = db.list_folders()
    for folder in folders:
        root = Path(folder["path"]).resolve(strict=False)
        try:
            resolved.relative_to(root)
        except ValueError:
            continue
        if require_write and folder["read_only"]:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.FILE_ACCESS_DENIED,
                    user_message="Write access denied: folder is authorized read-only.",
                    remediation="Grant write permission explicitly or write output to a writable folder.",
                    retryable=False,
                ),
                status_code=403,
            )
        return resolved

    raise EpinoAppException(
        EpinoError(
            code=EpinoErrorCode.FOLDER_PERMISSION_REVOKED,
            user_message="Folder access has not been granted or was revoked.",
            remediation="Authorize the parent folder in My Files before accessing this path.",
            retryable=False,
        ),
        status_code=403,
    )

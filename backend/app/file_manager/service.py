from datetime import datetime, timezone
from pathlib import Path

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db
from app.security.path_guard import validate_authorized_path

SUPPORTED_EXTENSIONS: dict[str, str] = {
    ".pdf": "PDF",
    ".docx": "DOCX",
    ".txt": "TXT",
    ".md": "TXT",
    ".csv": "CSV",
    ".xlsx": "XLSX",
    ".png": "IMAGE",
    ".jpg": "IMAGE",
    ".jpeg": "IMAGE",
    ".webp": "IMAGE",
    ".bmp": "IMAGE",
    ".mp3": "AUDIO",
    ".wav": "AUDIO",
    ".flac": "AUDIO",
    ".m4a": "AUDIO",
    ".ogg": "AUDIO",
    ".mp4": "VIDEO",
    ".mov": "VIDEO",
    ".mkv": "VIDEO",
    ".avi": "VIDEO",
    ".webm": "VIDEO",
}


def detect_file_type(path: Path) -> str:
    if path.is_dir():
        return "DIR"
    return SUPPORTED_EXTENSIONS.get(path.suffix.lower(), "OTHER")


def authorize_local_folder(folder_path: str, read_only: bool = True) -> dict:
    raw = Path(folder_path)
    if ".." in raw.parts or not raw.exists() or not raw.is_dir():
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message=f"Invalid directory '{folder_path}'.",
                remediation="Select an existing directory on your computer.",
                retryable=False,
            ),
            status_code=400,
        )
    canonical = str(raw.resolve(strict=True))
    return db.authorize_folder(canonical, read_only=read_only)


def revoke_local_folder(folder_path: str) -> bool:
    canonical = str(Path(folder_path).resolve(strict=False))
    return db.revoke_folder(canonical) or db.revoke_folder(folder_path)


def list_directory_contents(folder_path: str, query: str = "") -> list[dict]:
    root = validate_authorized_path(folder_path, require_write=False)
    if not root.is_dir():
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message="Target path is not a directory.",
                remediation="Provide an authorized directory path.",
                retryable=False,
            ),
            status_code=400,
        )
    q = query.strip().lower()
    entries: list[dict] = []
    for item in sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if q and q not in item.name.lower():
            continue
        stat = item.stat()
        entries.append(
            {
                "name": item.name,
                "path": str(item.resolve()),
                "is_dir": item.is_dir(),
                "file_type": detect_file_type(item),
                "size_bytes": 0 if item.is_dir() else stat.st_size,
                "modified_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
            }
        )
    return entries

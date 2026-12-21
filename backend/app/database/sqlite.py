from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import uuid

from app.core.config import settings
from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode


class LocalDatabase:
    """SQLite persistence for conversations, Task History, authorized folders, and index metadata."""

    def __init__(self, db_path: Path | None = None) -> None:
        self._db_path = db_path or settings.sqlite_path

    def _connect(self) -> sqlite3.Connection:
        try:
            self._db_path.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(self._db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.DATABASE_CONNECTION_FAILED,
                    user_message="Unable to open local SQLite database.",
                    remediation=f"Check write permissions on '{self._db_path}': {exc}",
                    retryable=True,
                ),
                status_code=500,
            ) from exc

    def init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS task_history (
                    id TEXT PRIMARY KEY,
                    user_request TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL,
                    tools_used TEXT NOT NULL,
                    output_location TEXT,
                    error_detail TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS authorized_folders (
                    id TEXT PRIMARY KEY,
                    path TEXT UNIQUE NOT NULL,
                    label TEXT NOT NULL,
                    read_only INTEGER NOT NULL DEFAULT 1,
                    indexed INTEGER NOT NULL DEFAULT 0,
                    file_count INTEGER,
                    granted_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS index_metadata (
                    file_path TEXT PRIMARY KEY,
                    folder_path TEXT NOT NULL,
                    mtime REAL NOT NULL,
                    chunk_count INTEGER NOT NULL,
                    indexed_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                """
            )

    def add_message(self, session_id: str, role: str, content: str) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        msg_id = str(uuid.uuid4())
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO conversations (id, session_id, role, content, created_at) VALUES (?, ?, ?, ?, ?)",
                (msg_id, session_id, role, content, now),
            )
        return {"id": msg_id, "session_id": session_id, "role": role, "content": content, "created_at": now}

    def list_messages(self, session_id: str = "default") -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, session_id, role, content, created_at FROM conversations WHERE session_id = ? ORDER BY created_at ASC",
                (session_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def clear_messages(self, session_id: str = "default") -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM conversations WHERE session_id = ?", (session_id,))

    def create_task(
        self,
        user_request: str,
        description: str,
        status: str = "Pending",
        tools_used: list[str] | None = None,
    ) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        task_id = str(uuid.uuid4())
        tools_json = json.dumps(tools_used or [])
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO task_history (id, user_request, description, status, tools_used, output_location, error_detail, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, NULL, NULL, ?, ?)
                """,
                (task_id, user_request, description, status, tools_json, now, now),
            )
        return {
            "id": task_id,
            "user_request": user_request,
            "description": description,
            "status": status,
            "tools_used": tools_used or [],
            "output_location": None,
            "error_detail": None,
            "created_at": now,
            "updated_at": now,
        }

    def update_task(
        self,
        task_id: str,
        status: str,
        tools_used: list[str] | None = None,
        output_location: str | None = None,
        error_detail: str | None = None,
    ) -> dict | None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            if tools_used is not None:
                conn.execute(
                    """
                    UPDATE task_history
                    SET status = ?, tools_used = ?, output_location = ?, error_detail = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (status, json.dumps(tools_used), output_location, error_detail, now, task_id),
                )
            else:
                conn.execute(
                    """
                    UPDATE task_history
                    SET status = ?, output_location = ?, error_detail = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (status, output_location, error_detail, now, task_id),
                )
            row = conn.execute("SELECT * FROM task_history WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            return None
        d = dict(row)
        d["tools_used"] = json.loads(d["tools_used"])
        return d

    def list_tasks(self, limit: int = 100) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM task_history ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        results: list[dict] = []
        for r in rows:
            d = dict(r)
            d["tools_used"] = json.loads(d["tools_used"])
            results.append(d)
        return results

    def authorize_folder(self, canonical_path: str, read_only: bool = True) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        label = Path(canonical_path).name or canonical_path
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO authorized_folders (id, path, label, read_only, indexed, file_count, granted_at)
                VALUES (?, ?, ?, ?, 0, NULL, ?)
                ON CONFLICT(path) DO UPDATE SET read_only = excluded.read_only
                """,
                (canonical_path, canonical_path, label, int(read_only), now),
            )
            row = conn.execute(
                "SELECT * FROM authorized_folders WHERE path = ?", (canonical_path,)
            ).fetchone()
        d = dict(row)
        d["read_only"] = bool(d["read_only"])
        d["indexed"] = bool(d["indexed"])
        return d

    def revoke_folder(self, canonical_path: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM authorized_folders WHERE path = ?", (canonical_path,)
            )
            conn.execute(
                "DELETE FROM index_metadata WHERE folder_path = ?", (canonical_path,)
            )
        return cur.rowcount > 0

    def list_folders(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM authorized_folders ORDER BY granted_at DESC"
            ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["read_only"] = bool(d["read_only"])
            d["indexed"] = bool(d["indexed"])
            out.append(d)
        return out

    def mark_folder_indexed(self, canonical_path: str, indexed: bool, file_count: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE authorized_folders SET indexed = ?, file_count = ? WHERE path = ?",
                (int(indexed), file_count, canonical_path),
            )

    def upsert_index_file(
        self, file_path: str, folder_path: str, mtime: float, chunk_count: int
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO index_metadata (file_path, folder_path, mtime, chunk_count, indexed_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(file_path) DO UPDATE SET mtime = excluded.mtime, chunk_count = excluded.chunk_count, indexed_at = excluded.indexed_at
                """,
                (file_path, folder_path, mtime, chunk_count, now),
            )

    def get_index_file_mtime(self, file_path: str) -> float | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT mtime FROM index_metadata WHERE file_path = ?", (file_path,)
            ).fetchone()
        return float(row["mtime"]) if row else None

    def get_settings(self) -> dict[str, str]:
        with self._connect() as conn:
            rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
        return {r["key"]: r["value"] for r in rows}

    def update_settings(self, updates: dict[str, str]) -> dict[str, str]:
        with self._connect() as conn:
            for key, value in updates.items():
                conn.execute(
                    """
                    INSERT INTO app_settings (key, value) VALUES (?, ?)
                    ON CONFLICT(key) DO UPDATE SET value = excluded.value
                    """,
                    (key, value),
                )
        return self.get_settings()

    def upsert_synced_task(self, task: dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO task_history (id, user_request, description, status, tools_used, output_location, error_detail, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    status = excluded.status,
                    tools_used = excluded.tools_used,
                    output_location = excluded.output_location,
                    error_detail = excluded.error_detail,
                    updated_at = excluded.updated_at
                WHERE excluded.updated_at >= task_history.updated_at
                """,
                (
                    task["id"],
                    task["user_request"],
                    task["description"],
                    task["status"],
                    json.dumps(task.get("tools_used", [])),
                    task.get("output_location"),
                    task.get("error_detail"),
                    task["created_at"],
                    task["updated_at"],
                ),
            )

    def upsert_synced_message(self, msg: dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO conversations (id, session_id, role, content, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    msg["id"],
                    msg.get("session_id", "default"),
                    msg["role"],
                    msg["content"],
                    msg["created_at"],
                ),
            )


db = LocalDatabase()

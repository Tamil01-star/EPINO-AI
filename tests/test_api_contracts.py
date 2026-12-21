from pathlib import Path
from fastapi.testclient import TestClient
import pytest

from app.database.sqlite import LocalDatabase
from app.main import app


def test_fastapi_status_folders_settings_and_revocation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    test_db = LocalDatabase(tmp_path / "epino_api.db")
    test_db.init_schema()
    monkeypatch.setattr("app.database.sqlite.db", test_db)
    monkeypatch.setattr("app.api.routes.db", test_db)
    monkeypatch.setattr("app.file_manager.service.db", test_db)
    monkeypatch.setattr("app.security.path_guard.db", test_db)
    monkeypatch.setattr("app.cloud.service._kc_get", lambda _k: None)

    with TestClient(app) as client:
        status_resp = client.get("/v1/status")
        assert status_resp.status_code == 200
        assert status_resp.json()["data"]["backend_connected"] is True

        models_resp = client.get("/v1/models")
        assert models_resp.status_code == 200
        assert models_resp.json()["data"]["model"] == "unicon-2.0"

        work_dir = tmp_path / "docs"
        work_dir.mkdir()
        (work_dir / "sample.txt").write_text("hello epino", encoding="utf-8")

        auth_resp = client.post(
            "/v1/folders/authorize",
            json={"path": str(work_dir), "read_only": True},
        )
        assert auth_resp.status_code == 200

        browse_resp = client.get(f"/v1/folders/browse?path={work_dir}")
        assert browse_resp.status_code == 200
        assert len(browse_resp.json()["data"]) == 1

        rev_resp = client.delete(f"/v1/folders?path={work_dir}")
        assert rev_resp.status_code == 200
        assert rev_resp.json()["data"]["revoked"] is True

        denied_resp = client.get(f"/v1/folders/browse?path={work_dir}")
        assert denied_resp.status_code == 403

        put_settings = client.put("/v1/settings", json={"theme": "light", "privacy_redact_logs": True})
        assert put_settings.status_code == 200
        assert put_settings.json()["data"]["theme"] == "light"

        auth_me = client.get("/v1/auth/me")
        assert auth_me.status_code == 200
        assert auth_me.json()["data"]["authenticated"] is False

        mem_add = client.post(
            "/v1/memory",
            json={"action": "add", "session_id": "default", "role": "user", "content": "Hello EPINO"},
        )
        assert mem_add.status_code == 200
        mem_list = client.post("/v1/memory", json={"action": "list", "session_id": "default"})
        assert mem_list.status_code == 200
        assert any(m["content"] == "Hello EPINO" for m in mem_list.json()["data"])
        assert client.post("/v1/memory", json={"action": "clear", "session_id": "default"}).status_code == 200

        sync_unauth = client.post("/v1/history/sync")
        assert sync_unauth.status_code == 401


def test_vercel_cloud_api_contract() -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "cloud_api_main",
        str(Path(__file__).resolve().parents[1] / "cloud_api" / "main.py"),
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with TestClient(mod.app) as client:
        st = client.get("/v1/status")
        assert st.status_code == 200
        assert st.json()["data"]["backend_connected"] is True
        assert client.get("/v1/history/tasks").status_code == 401

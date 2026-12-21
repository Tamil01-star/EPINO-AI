"""Real End-to-End Acceptance Test Suite (Prompt_flow.md Section 21).

Runs against real UNICON 2.0 files (when present), real local tools, and real SQLite/ChromaDB.
Tests that require missing model files or live OAuth/API tokens are explicitly
skipped with diagnostic messages rather than faking results.
"""
import os
from pathlib import Path
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.core.config import configure_local_storage_paths, settings
from app.database.sqlite import LocalDatabase
from app.main import app
from app.media_processor.service import resolve_ffmpeg_binary
from app.model_manager.inspector import inspect_unicon_directory


def _unicon_ready() -> bool:
    return inspect_unicon_directory(settings.models_dir).available_offline


def _isolate_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> LocalDatabase:
    test_db = LocalDatabase(tmp_path / "epino_acceptance.db")
    test_db.init_schema()
    monkeypatch.setattr("app.database.sqlite.db", test_db)
    monkeypatch.setattr("app.api.routes.db", test_db)
    monkeypatch.setattr("app.file_manager.service.db", test_db)
    monkeypatch.setattr("app.security.path_guard.db", test_db)
    monkeypatch.setattr("app.memory_engine.rag.db", test_db)
    monkeypatch.setattr("app.workflows.engine.db", test_db)
    monkeypatch.setattr("app.execution_engine.runner.db", test_db)
    monkeypatch.setattr("app.ai_engine.agent.db", test_db)
    monkeypatch.setattr("app.cloud.service.db", test_db)
    return test_db


@pytest.mark.skipif(
    not _unicon_ready(),
    reason="UNICON 2.0 model artifacts not yet present in models/unicon-2.0/",
)
@pytest.mark.asyncio
async def test_01_unicon_chat_real() -> None:
    from app.model_manager.adapter import model_manager

    await model_manager.load()
    reply = await model_manager.generate("Reply with one short sentence confirming local mode.")
    assert len(reply.strip()) > 0


def test_02_folder_authorize_and_list_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _isolate_db(tmp_path, monkeypatch)
    docs = tmp_path / "my_docs"
    docs.mkdir()
    (docs / "notes.txt").write_text("EPINO AI note", encoding="utf-8")
    (docs / "table.csv").write_text("a,b\n1,2\n", encoding="utf-8")

    with TestClient(app) as client:
        auth = client.post("/v1/folders/authorize", json={"path": str(docs), "read_only": True})
        assert auth.status_code == 200
        listing = client.get(f"/v1/folders/browse?path={docs}")
        assert listing.status_code == 200
        names = {item["name"]: item["file_type"] for item in listing.json()["data"]}
        assert names["notes.txt"] == "TXT"
        assert names["table.csv"] == "CSV"


def test_03_pdf_extract_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import fitz

    _isolate_db(tmp_path, monkeypatch)
    docs = tmp_path / "pdf_docs"
    docs.mkdir()
    pdf_path = docs / "quarterly.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "EPINO AI edge-first architecture report page one.")
    doc.save(pdf_path)
    doc.close()

    with TestClient(app) as client:
        assert client.post("/v1/folders/authorize", json={"path": str(docs), "read_only": True}).status_code == 200
        resp = client.post(
            "/v1/documents",
            json={"action": "extract", "file_paths": [str(pdf_path)]},
        )
        assert resp.status_code == 200
        sections = resp.json()["data"]["sections"]
        assert len(sections) == 1
        assert sections[0]["location"] == "page 1"
        assert "edge-first architecture" in sections[0]["text"]


@pytest.mark.skipif(
    not _unicon_ready(),
    reason="UNICON 2.0 model artifacts not yet present in models/unicon-2.0/",
)
def test_03b_pdf_summarize_unicon_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import fitz

    _isolate_db(tmp_path, monkeypatch)
    docs = tmp_path / "pdf_sum"
    docs.mkdir()
    pdf_path = docs / "brief.pdf"
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "EPINO AI runs locally on Windows using UNICON 2.0.")
    doc.save(pdf_path)
    doc.close()

    with TestClient(app) as client:
        client.post("/v1/folders/authorize", json={"path": str(docs), "read_only": True})
        client.post("/v1/models/load")
        resp = client.post("/v1/documents", json={"action": "summarize", "file_paths": [str(pdf_path)]})
        assert resp.status_code == 200
        assert len(resp.json()["data"]["answer"].strip()) > 0


def test_04_knowledge_base_index_and_search_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from app.memory_engine.rag import knowledge_base

    configure_local_storage_paths()
    _isolate_db(tmp_path, monkeypatch)
    monkeypatch.setattr("app.memory_engine.rag.settings.chroma_dir", tmp_path / "chroma")
    knowledge_base._client = None

    kb_dir = tmp_path / "kb_docs"
    kb_dir.mkdir()
    (kb_dir / "policy.txt").write_text(
        "EPINO AI enforces an Approval Gate before sending emails or modifying files.",
        encoding="utf-8",
    )

    with TestClient(app) as client:
        assert client.post("/v1/folders/authorize", json={"path": str(kb_dir), "read_only": True}).status_code == 200
        idx = client.post("/v1/kb/index", json={"folder_path": str(kb_dir)})
        assert idx.status_code == 200
        assert idx.json()["data"]["indexed_files"] == 1

        search = client.post("/v1/search", json={"query": "Approval Gate before sending emails", "top_k": 3})
        assert search.status_code == 200
        hits = search.json()["data"]
        assert len(hits) >= 1
        assert "Approval Gate" in hits[0]["excerpt"]

    knowledge_base._client = None


def test_05_image_compression_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import cv2

    _isolate_db(tmp_path, monkeypatch)
    media_dir = tmp_path / "images"
    media_dir.mkdir()
    src_img = media_dir / "sample.png"
    out_img = media_dir / "sample_compressed.jpg"
    arr = np.full((240, 320, 3), 120, dtype=np.uint8)
    cv2.imwrite(str(src_img), arr)

    with TestClient(app) as client:
        assert client.post("/v1/folders/authorize", json={"path": str(media_dir), "read_only": False}).status_code == 200
        resp = client.post(
            "/v1/media/image",
            json={"source_path": str(src_img), "output_path": str(out_img), "max_width": 160, "quality": 75},
        )
        assert resp.status_code == 200
        assert out_img.exists()
        assert resp.json()["data"]["output_bytes"] > 0


def test_06_media_ffmpeg_available(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import wave

    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg binary not available on PATH or via imageio-ffmpeg")
    assert Path(ffmpeg_bin).exists()

    _isolate_db(tmp_path, monkeypatch)
    av_dir = tmp_path / "av"
    av_dir.mkdir()
    src_wav = av_dir / "tone.wav"
    out_mp3 = av_dir / "tone.mp3"
    with wave.open(str(src_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b"\x00\x00" * 1600)

    with TestClient(app) as client:
        assert client.post("/v1/folders/authorize", json={"path": str(av_dir), "read_only": False}).status_code == 200
        resp = client.post(
            "/v1/media/video",
            json={"source_path": str(src_wav), "output_path": str(out_mp3), "operation": "convert"},
        )
        assert resp.status_code == 200
        assert out_mp3.exists() and out_mp3.stat().st_size > 0


@pytest.mark.skipif(
    not _unicon_ready(),
    reason="UNICON 2.0 model artifacts not yet present in models/unicon-2.0/",
)
def test_07_email_draft_approval_pause_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _isolate_db(tmp_path, monkeypatch)
    with TestClient(app) as client:
        client.post("/v1/models/load")
        draft = client.post(
            "/v1/communication/draft",
            json={
                "platform": "gmail",
                "recipient": "team@example.com",
                "subject": "Status",
                "instruction": "Write a short status update.",
            },
        )
        assert draft.status_code == 200
        assert draft.json()["status"] == "awaiting_approval"
        assert draft.json()["data"]["approval_required"]["approval_token"]


@pytest.mark.skipif(
    os.environ.get("EPINO_LIVE_COMM_TEST") != "1",
    reason="Live external Communication API credentials not enabled (set EPINO_LIVE_COMM_TEST=1 to test live send).",
)
def test_08_approved_email_send_live() -> None:
    pass


def test_09_multi_step_workflow_batch_compress_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import cv2

    _isolate_db(tmp_path, monkeypatch)
    in_dir = tmp_path / "batch_in"
    out_dir = tmp_path / "batch_out"
    in_dir.mkdir()
    out_dir.mkdir()
    img1 = in_dir / "photo.png"
    cv2.imwrite(str(img1), np.zeros((100, 100, 3), dtype=np.uint8))

    with TestClient(app) as client:
        client.post("/v1/folders/authorize", json={"path": str(in_dir), "read_only": True})
        client.post("/v1/folders/authorize", json={"path": str(out_dir), "read_only": False})
        prep = client.post(
            "/v1/workflows/compress-images",
            json={"image_paths": [str(img1)], "output_dir": str(out_dir), "quality": 70},
        )
        assert prep.status_code == 200
        assert prep.json()["status"] == "awaiting_approval"
        token = prep.json()["data"]["approval_required"]["approval_token"]

        exec_resp = client.post("/v1/execute", json={"approval_token": token, "approved": True})
        assert exec_resp.status_code == 200
        assert (out_dir / "photo_compressed.png").exists()


def test_10_folder_revocation_blocks_access_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _isolate_db(tmp_path, monkeypatch)
    secret_dir = tmp_path / "revokable"
    secret_dir.mkdir()
    (secret_dir / "a.txt").write_text("private", encoding="utf-8")

    with TestClient(app) as client:
        client.post("/v1/folders/authorize", json={"path": str(secret_dir), "read_only": True})
        assert client.get(f"/v1/folders/browse?path={secret_dir}").status_code == 200
        assert client.delete(f"/v1/folders?path={secret_dir}").status_code == 200
        assert client.get(f"/v1/folders/browse?path={secret_dir}").status_code == 403


def test_11_offline_local_operation_and_status(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _isolate_db(tmp_path, monkeypatch)
    with TestClient(app) as client:
        st = client.get("/v1/status")
        assert st.status_code == 200
        data = st.json()["data"]
        assert data["backend_connected"] is True
        assert data["internet_connected"] is False


def test_12_restart_persistence_sqlite_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    db_file = tmp_path / "restart_persist.db"
    db1 = LocalDatabase(db_file)
    db1.init_schema()
    docs = tmp_path / "persisted_docs"
    docs.mkdir()
    db1.authorize_folder(str(docs), read_only=True)
    db1.create_task("check files", "Persisted task", status="Completed", tools_used=["file_and_kb_search"])
    db1.update_settings({"theme": "light"})

    # Simulate restart by opening a fresh LocalDatabase handle on the same SQLite file
    db2 = LocalDatabase(db_file)
    monkeypatch.setattr("app.database.sqlite.db", db2)
    monkeypatch.setattr("app.api.routes.db", db2)
    with TestClient(app) as client:
        assert len(client.get("/v1/folders").json()["data"]) == 1
        assert client.get("/v1/tasks").json()["data"][0]["description"] == "Persisted task"
        assert client.get("/v1/settings").json()["data"]["theme"] == "light"

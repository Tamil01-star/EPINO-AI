"""Real End-to-End Acceptance Test Suite (Prompt_flow.md Section 21).

Runs against real UNICON 2.0 files, real local tools, and real SQLite persistence.
Tests that require missing model files or live OAuth/API tokens are explicitly
skipped with diagnostic messages rather than faking results.
"""
from pathlib import Path
import shutil
import pytest

from app.core.config import settings
from app.model_manager.inspector import inspect_unicon_directory


def _unicon_ready() -> bool:
    return inspect_unicon_directory(settings.models_dir).available_offline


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


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg binary not installed on PATH")
def test_06_media_ffmpeg_available() -> None:
    assert Path(shutil.which("ffmpeg") or "").exists()

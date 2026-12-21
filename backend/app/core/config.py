import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for EPINO AI local backend.

    All application data, caches, indexes, and temp files stay strictly inside
    `E:\\project\\EPINO AI` (`local_data/` and `models/`).
    """

    model_config = SettingsConfigDict(env_prefix="EPINO_", extra="ignore")

    host: str = "127.0.0.1"
    port: int = 8742
    model_name: str = "unicon-2.0"
    project_root: Path = Path(__file__).resolve().parents[3]
    models_dir: Path = project_root / "models" / "unicon-2.0"
    local_data_dir: Path = project_root / "local_data"
    sqlite_path: Path = local_data_dir / "epino.db"
    chroma_dir: Path = local_data_dir / "chroma"
    faiss_dir: Path = local_data_dir / "faiss"
    cache_dir: Path = local_data_dir / "cache"
    temp_dir: Path = local_data_dir / "temp"
    logs_dir: Path = local_data_dir / "logs"
    ollama_base_url: str = "http://127.0.0.1:11434"
    storage_quota_gb: float = 100.0
    min_free_storage_gb: float = 1.0
    api_token: str = ""
    cloud_api_url: str = ""
    supabase_url: str = ""
    supabase_anon_key: str = ""


settings = Settings()


def configure_local_storage_paths() -> dict[str, str]:
    """Ensures all runtime data, ML caches, models, and temp files remain inside `E:\\project\\EPINO AI`."""
    hf_dir = settings.cache_dir / "huggingface"
    st_dir = settings.cache_dir / "sentence_transformers"
    torch_dir = settings.cache_dir / "torch"
    ollama_models_dir = settings.project_root / "models" / "ollama"

    for directory in (
        settings.local_data_dir,
        settings.chroma_dir,
        settings.faiss_dir,
        hf_dir,
        st_dir,
        torch_dir,
        settings.temp_dir,
        settings.logs_dir,
        ollama_models_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)

    env_bindings = {
        "HF_HOME": str(hf_dir),
        "TRANSFORMERS_CACHE": str(hf_dir),
        "SENTENCE_TRANSFORMERS_HOME": str(st_dir),
        "TORCH_HOME": str(torch_dir),
        "TMP": str(settings.temp_dir),
        "TEMP": str(settings.temp_dir),
        "OLLAMA_MODELS": str(ollama_models_dir),
    }
    resolved_root = Path(os.path.normcase(os.path.abspath(str(settings.project_root.resolve()))))
    for key, val in env_bindings.items():
        current = os.environ.get(key, "")
        in_project = False
        if current:
            try:
                Path(os.path.normcase(os.path.abspath(str(Path(current).resolve())))).relative_to(resolved_root)
                in_project = True
            except ValueError:
                in_project = False
        if not in_project:
            os.environ[key] = val
    return env_bindings

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for EPINO AI local backend."""

    model_config = SettingsConfigDict(env_prefix="EPINO_", extra="ignore")

    host: str = "127.0.0.1"
    port: int = 8742
    model_name: str = "umicon-2.0"
    project_root: Path = Path(__file__).resolve().parents[3]
    models_dir: Path = project_root / "models" / "umicon-2.0"
    local_data_dir: Path = project_root / "local_data"
    sqlite_path: Path = local_data_dir / "epino.db"
    chroma_dir: Path = local_data_dir / "chroma"
    faiss_dir: Path = local_data_dir / "faiss"
    ollama_base_url: str = "http://127.0.0.1:11434"
    storage_quota_gb: float = 100.0
    min_free_storage_gb: float = 1.0
    api_token: str = ""


settings = Settings()

from dataclasses import dataclass
from pathlib import Path
import json


@dataclass
class ModelInspectionResult:
    available_offline: bool
    runtime: str | None
    model_path: Path
    missing_artifacts: list[str]
    disk_gb: float | None
    manifest: dict | None


def inspect_unicon_directory(model_dir: Path) -> ModelInspectionResult:
    """Inspects `models/unicon-2.0/` without assuming or substituting another model."""
    if not model_dir.exists() or not model_dir.is_dir():
        return ModelInspectionResult(
            available_offline=False,
            runtime=None,
            model_path=model_dir,
            missing_artifacts=[
                f"Directory '{model_dir}' does not exist.",
                "Expected UNICON 2.0 manifest (model_config.json / config.json) and model weights (.safetensors, .pt, .gguf, or Modelfile).",
            ],
            disk_gb=0.0,
            manifest=None,
        )

    files = [p for p in model_dir.rglob("*") if p.is_file() and p.name != "README.md"]
    if not files:
        return ModelInspectionResult(
            available_offline=False,
            runtime=None,
            model_path=model_dir,
            missing_artifacts=[
                "No UNICON 2.0 weights, tokenizer, or Modelfile found in models/unicon-2.0/.",
            ],
            disk_gb=0.0,
            manifest=None,
        )

    total_bytes = sum(p.stat().st_size for p in files)
    disk_gb = round(total_bytes / (1024**3), 3)
    names = {p.name.lower() for p in files}
    suffixes = {p.suffix.lower() for p in files}

    manifest: dict | None = None
    for cfg_name in ("model_config.json", "config.json"):
        cfg_path = model_dir / cfg_name
        if cfg_path.exists():
            try:
                manifest = json.loads(cfg_path.read_text(encoding="utf-8"))
                break
            except Exception:
                manifest = None

    has_hf_weights = ".safetensors" in suffixes or ".bin" in suffixes or ".pt" in suffixes
    has_gguf = ".gguf" in suffixes
    has_modelfile = "modelfile" in names

    missing: list[str] = []
    runtime: str | None = None
    if has_gguf:
        runtime = "llama.cpp"
    elif has_modelfile:
        runtime = "ollama"
    elif has_hf_weights:
        runtime = "transformers-pytorch"
        if "config.json" not in names and "model_config.json" not in names:
            missing.append("Missing config.json / model_config.json for Hugging Face / PyTorch weights.")
        if not any(t in names for t in ("tokenizer.json", "tokenizer.model", "tokenizer_config.json")):
            missing.append("Missing tokenizer files (tokenizer.json / tokenizer.model).")
    else:
        missing.append("No supported local weights (.safetensors, .pt, .bin, .gguf, or Modelfile) found.")

    return ModelInspectionResult(
        available_offline=len(missing) == 0 and runtime is not None,
        runtime=runtime,
        model_path=model_dir,
        missing_artifacts=missing,
        disk_gb=disk_gb,
        manifest=manifest,
    )

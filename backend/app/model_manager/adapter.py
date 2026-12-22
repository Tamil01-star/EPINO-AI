import asyncio
import os
import shutil
import subprocess
import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import httpx

from app.core.config import settings
from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.model_manager.inspector import ModelInspectionResult, inspect_unicon_directory


class UniconModelAdapter(ABC):
    """Clean local model adapter interface for UNICON 2.0 (never connects cloud LLM APIs)."""

    @abstractmethod
    async def load(self) -> None: ...

    @abstractmethod
    async def unload(self) -> None: ...

    @abstractmethod
    async def generate(self, prompt: str, system_prompt: str = "") -> str: ...


class OllamaUniconAdapter(UniconModelAdapter):
    """Local Ollama adapter bound explicitly to an inspected UNICON 2.0 tag."""

    def __init__(self, model_tag: str, base_url: str) -> None:
        self._model_tag = model_tag
        self._base_url = base_url.rstrip("/")
        self.loaded = False

    async def _ensure_local_ollama_running(self) -> bool:
        """Start the project-local Ollama daemon if it is not yet listening."""
        local_exe = settings.local_data_dir / "toolchains" / "ollama" / "ollama.exe"
        ollama_bin = str(local_exe) if local_exe.is_file() else shutil.which("ollama")
        if not ollama_bin:
            return False

        ollama_models_dir = settings.project_root / "models" / "ollama"
        ollama_models_dir.mkdir(parents=True, exist_ok=True)
        logs_dir = settings.logs_dir / "ollama"
        logs_dir.mkdir(parents=True, exist_ok=True)

        env = os.environ.copy()
        env["OLLAMA_MODELS"] = str(ollama_models_dir)
        creationflags = 0x0800_0000 if sys.platform == "win32" else 0  # CREATE_NO_WINDOW
        log_file = (logs_dir / "server.log").open("a", encoding="utf-8")
        try:
            subprocess.Popen(
                [ollama_bin, "serve"],
                cwd=str(Path(ollama_bin).parent),
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log_file,
                stderr=log_file,
                creationflags=creationflags,
                start_new_session=True,
            )
        finally:
            log_file.close()

        for _ in range(10):
            await asyncio.sleep(0.5)
            try:
                async with httpx.AsyncClient(timeout=2.0) as client:
                    resp = await client.get(f"{self._base_url}/api/tags")
                    if resp.status_code < 500:
                        return True
            except httpx.ConnectError:
                continue
        return False

    async def load(self) -> None:
        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                resp = await client.get(f"{self._base_url}/api/tags")
            except httpx.ConnectError as exc:
                if await self._ensure_local_ollama_running():
                    resp = await client.get(f"{self._base_url}/api/tags")
                else:
                    raise EpinoAppException(
                        EpinoError(
                            code=EpinoErrorCode.MODEL_UNAVAILABLE,
                            user_message="Local Ollama service is not reachable at 127.0.0.1:11434.",
                            remediation="Start Ollama (local_data/toolchains/ollama/ollama.exe) and retry loading UNICON 2.0.",
                            retryable=True,
                        ),
                        status_code=503,
                    ) from exc
            try:
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.MODEL_UNAVAILABLE,
                        user_message=f"Local Ollama returned HTTP {exc.response.status_code}.",
                        remediation="Check local_data/logs/ollama/server.log.",
                        retryable=True,
                    ),
                    status_code=503,
                ) from exc
            tags = [m.get("name", "") for m in resp.json().get("models", [])]
            if not any(self._model_tag in t for t in tags):
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.MODEL_UNAVAILABLE,
                        user_message=f"UNICON 2.0 model tag '{self._model_tag}' is not registered in local Ollama.",
                        remediation="Create/register the UNICON 2.0 model in Ollama from models/unicon-2.0/Modelfile.",
                        retryable=False,
                    ),
                    status_code=503,
                )
        self.loaded = True

    async def unload(self) -> None:
        if self.loaded:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    await client.post(
                        f"{self._base_url}/api/generate",
                        json={"model": self._model_tag, "keep_alive": 0},
                    )
            except Exception:
                pass
        self.loaded = False

    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        if not self.loaded:
            await self.load()
        payload = {
            "model": self._model_tag,
            "stream": False,
            "keep_alive": "15m",
            "messages": [
                *(
                    [{"role": "system", "content": system_prompt}]
                    if system_prompt
                    else []
                ),
                {"role": "user", "content": prompt},
            ],
        }
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                try:
                    resp = await client.post(f"{self._base_url}/api/chat", json=payload)
                except httpx.ConnectError:
                    await self.load()
                    resp = await client.post(f"{self._base_url}/api/chat", json=payload)
                resp.raise_for_status()
                return str(resp.json().get("message", {}).get("content", ""))
        except EpinoAppException:
            raise
        except (httpx.ConnectError, httpx.HTTPStatusError) as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.MODEL_UNAVAILABLE,
                    user_message="UNICON 2.0 inference failed because local Ollama is unavailable.",
                    remediation=str(exc),
                    retryable=True,
                ),
                status_code=503,
            ) from exc


class TransformersUniconAdapter(UniconModelAdapter):
    """Local PyTorch + Hugging Face Transformers adapter for models/unicon-2.0/."""

    def __init__(self, model_dir: str) -> None:
        self._model_dir = model_dir
        self._tokenizer: Any = None
        self._model: Any = None
        self.loaded = False

    async def load(self) -> None:
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.MODEL_LOAD_FAILED,
                    user_message="PyTorch / Hugging Face Transformers packages are not installed.",
                    remediation="Install backend dependencies from backend/requirements.txt.",
                    retryable=False,
                ),
                status_code=500,
            ) from exc

        device = "cuda" if torch.cuda.is_available() else "cpu"
        self._tokenizer = AutoTokenizer.from_pretrained(self._model_dir, local_files_only=True)
        self._model = AutoModelForCausalLM.from_pretrained(
            self._model_dir, local_files_only=True
        ).to(device)
        self._model.eval()
        self.loaded = True

    async def unload(self) -> None:
        self._model = None
        self._tokenizer = None
        self.loaded = False

    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        if not self.loaded or self._model is None or self._tokenizer is None:
            await self.load()
        import torch

        full_prompt = f"{system_prompt}\n\n{prompt}".strip() if system_prompt else prompt
        inputs = self._tokenizer(full_prompt, return_tensors="pt").to(self._model.device)
        with torch.no_grad():
            output_ids = self._model.generate(**inputs, max_new_tokens=512)
        return str(self._tokenizer.decode(output_ids[0], skip_special_tokens=True))


class LlamaCppUniconAdapter(UniconModelAdapter):
    """Local llama.cpp GGUF adapter for models/unicon-2.0/."""

    def __init__(self, model_dir: str) -> None:
        self._model_dir = Path(model_dir)
        self._llm: Any = None
        self.loaded = False

    async def load(self) -> None:
        try:
            from llama_cpp import Llama
        except ImportError as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.MODEL_LOAD_FAILED,
                    user_message="llama-cpp-python package is not installed for .gguf inference.",
                    remediation="Install llama-cpp-python or use a Modelfile (Ollama) / Hugging Face weights.",
                    retryable=False,
                ),
                status_code=503,
            ) from exc

        gguf_files = sorted(self._model_dir.rglob("*.gguf"))
        if not gguf_files:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.MODEL_UNAVAILABLE,
                    user_message="No .gguf weight file found in models/unicon-2.0/.",
                    remediation="Place a UNICON 2.0 .gguf file in models/unicon-2.0/.",
                    retryable=False,
                ),
                status_code=503,
            )
        self._llm = Llama(model_path=str(gguf_files[0]), n_ctx=4096, verbose=False)
        self.loaded = True

    async def unload(self) -> None:
        self._llm = None
        self.loaded = False

    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        if not self.loaded or self._llm is None:
            await self.load()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        res = self._llm.create_chat_completion(messages=messages, max_tokens=512)
        return str(res["choices"][0]["message"]["content"])


class UniconModelManager:
    """Truthful manager for local UNICON 2.0 inspection, loading, and inference."""

    def __init__(self) -> None:
        self._adapter: UniconModelAdapter | None = None
        self._loaded = False

    def inspect(self) -> ModelInspectionResult:
        return inspect_unicon_directory(settings.models_dir)

    def get_status(self) -> dict[str, Any]:
        info = self.inspect()
        status = "ready" if self._loaded else ("unavailable" if not info.available_offline else "unavailable")
        if info.available_offline and not self._loaded:
            status = "unavailable"
        return {
            "model": "unicon-2.0",
            "status": "ready" if self._loaded else "unavailable",
            "available_offline": info.available_offline,
            "loaded": self._loaded,
            "runtime": info.runtime,
            "model_path": str(info.model_path),
            "missing_artifacts": info.missing_artifacts,
            "memory_mb": None,
            "disk_gb": info.disk_gb,
            "error": None
            if info.available_offline
            else EpinoError(
                code=EpinoErrorCode.MODEL_UNAVAILABLE,
                user_message="UNICON 2.0 model files are not available in models/unicon-2.0/.",
                remediation="Place trained UNICON 2.0 weights/config or Modelfile in models/unicon-2.0/.",
                retryable=False,
            ).model_dump(),
        }

    async def load(self) -> dict[str, Any]:
        info = self.inspect()
        if not info.available_offline:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.MODEL_UNAVAILABLE,
                    user_message="Cannot load UNICON 2.0 because model files are missing.",
                    remediation=" ".join(info.missing_artifacts),
                    retryable=False,
                ),
                status_code=503,
            )
        if info.runtime == "ollama":
            self._adapter = OllamaUniconAdapter("unicon-2.0", settings.ollama_base_url)
        elif info.runtime == "transformers-pytorch":
            self._adapter = TransformersUniconAdapter(str(info.model_path))
        elif info.runtime == "llama.cpp":
            self._adapter = LlamaCppUniconAdapter(str(info.model_path))
        else:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.MODEL_LOAD_FAILED,
                    user_message=f"Runtime '{info.runtime}' requires explicit adapter configuration.",
                    remediation="Install llama-cpp-python or provide a compatible UNICON 2.0 runtime config.",
                    retryable=False,
                ),
                status_code=501,
            )
        await self._adapter.load()
        self._loaded = True
        return self.get_status()

    async def unload(self) -> dict[str, Any]:
        if self._adapter is not None:
            await self._adapter.unload()
        self._loaded = False
        return self.get_status()

    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        if (not self._loaded or self._adapter is None) and self.inspect().available_offline:
            await self.load()
        if not self._loaded or self._adapter is None:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.MODEL_UNAVAILABLE,
                    user_message="UNICON 2.0 is not loaded.",
                    remediation="Inspect models/unicon-2.0/ and load UNICON 2.0 from Model Manager first.",
                    retryable=False,
                ),
                status_code=503,
            )
        return await self._adapter.generate(prompt, system_prompt=system_prompt)


model_manager = UniconModelManager()

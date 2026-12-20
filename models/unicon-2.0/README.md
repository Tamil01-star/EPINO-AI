# UNICON 2.0 Model Directory

Place your local **UNICON 2.0** artifacts here before loading the model in EPINO AI:

- **PyTorch / Hugging Face format:** `config.json` (or `model_config.json`), model weights (`.safetensors` / `.pt` / `.bin`), and tokenizer files (`tokenizer.json` / `tokenizer.model` / `tokenizer_config.json`).
- **GGUF (`llama.cpp`) format:** `.gguf` model file + `model_config.json`.
- **Ollama format:** `Modelfile` defining the local `unicon-2.0` model.

> **Strict Rule:** EPINO AI will never silently substitute another model or connect external cloud AI model APIs if these files are missing.

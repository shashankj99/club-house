# Package and model decisions

Research checked December 7, 2026. The workshop uses public Hugging Face GGUF weights and runs both models on each workstation through Ollama. Local inference has zero per-call fees and works offline after setup. Hugging Face supplies the model files. The CLI uses no hosted inference endpoints, paid services, or API keys. [Hugging Face GGUF integration](https://huggingface.co/docs/hub/ollama) · [Ollama local operation](https://docs.ollama.com/faq#does-ollama-send-my-prompts-and-answers-back-to-ollamacom)

## Direct runtime dependencies

| Package | Use and rationale |
| --- | --- |
| `chromadb` on PyPI | Run `PersistentClient` in the CLI process. Store the FAQ passages, labels, and explicit vectors, then query by vector so students can inspect embeddings independently. Chroma is required by the proposal. [PyPI](https://pypi.org/project/chromadb/) · [Query API](https://docs.trychroma.com/docs/querying-collections/query-and-get) |
| `ollama` on PyPI | Use the official synchronous client for `Client.embed` and `Client.chat`. Both calls go to the same loopback runtime, so the Python app needs one model SDK. [PyPI](https://pypi.org/project/ollama/) · [Embedding API](https://docs.ollama.com/api/embed) · [Chat API](https://docs.ollama.com/api/chat) |
| Ollama desktop or CLI | Install separately from the Python package. It loads both GGUF models and serves the local HTTP endpoints. Keep its default loopback binding and disable cloud features with `OLLAMA_NO_CLOUD=1` in the server environment or the documented server setting. [Install](https://ollama.com/download) · [Local configuration](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) |

The workshop baseline is 64-bit CPython 3.12, which is the default Python on Ubuntu 24.04 LTS. Keep the existing CPython 3.14.7 workspace usable as an additional development environment. Chroma 1.5.3 shipped its Python 3.14 compatibility fix. Use features available in Python 3.12 and pin dependencies after installing them on each target. [Ubuntu 24.04 release notes](https://documentation.ubuntu.com/release-notes/24.04/) · [Chroma 1.5.3 release](https://github.com/chroma-core/chroma/releases/tag/1.5.3)

Use the Python standard library for the CLI (`argparse`), paths and data (`pathlib`, `json`), cosine similarity (`math`), index fingerprints (`hashlib`), and temporary setup-check storage (`tempfile`). [Python standard library](https://docs.python.org/3.12/library/)

## Workshop platform setup

| Validation target | Python environment from the project root | Native Ollama setup |
| --- | --- | --- |
| Windows 11 x86-64 | PowerShell with the Python launcher. Run `py -3.12 -m venv .venv`. Use `.\.venv\Scripts\python.exe` for pip and the CLI. | Install and run Ollama for Windows. Set `OLLAMA_NO_CLOUD=1` in the user environment and restart Ollama from its tray icon or Start menu. The walkthrough uses native PowerShell. [Windows installation](https://docs.ollama.com/windows) |
| Ubuntu 24.04 LTS x86-64 | Install the distribution's `python3-venv` package if needed, then run `python3.12 -m venv .venv`. Use `.venv/bin/python`. | Install native Ollama for the machine's architecture. With systemd, put `Environment="OLLAMA_NO_CLOUD=1"` under `[Service]` in an Ollama service override, then reload systemd and restart the service. For a foreground process, use `OLLAMA_NO_CLOUD=1 ollama serve`. [Linux installation and service configuration](https://docs.ollama.com/linux) |
| macOS 14+ Apple Silicon | Run `python3.12 -m venv .venv` and use `.venv/bin/python`. | Install Ollama for macOS. Set `disable_ollama_cloud` to `true` in `~/.ollama/server.json` and restart Ollama. [macOS installation](https://docs.ollama.com/macos) |

Install the project dependencies with the selected virtual environment interpreter's `-m pip`. Activation is optional. Create the environment separately on each workstation. [Python venv documentation](https://docs.python.org/3.12/library/venv.html) · [Ollama local-only configuration](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features)

Chroma 1.5.9 publishes wheels for Windows x86-64, glibc Linux x86-64 and ARM64, and macOS ARM64 and x86-64. ONNX Runtime, a Chroma dependency, also publishes CPython 3.12 wheels for the three validation targets. These files establish package availability. Verify the complete dependency set with a clean wheel installation on each target. Validate additional host configurations such as Linux ARM64 or Intel macOS separately if the cohort uses them. [Chroma wheels](https://pypi.org/project/chromadb/1.5.9/#files) · [ONNX Runtime wheels](https://pypi.org/project/onnxruntime/#files)

Chroma 1.5.9 requires SQLite 3.35 or newer through the Python interpreter. Use the virtual environment interpreter with `-c "import sqlite3; print(sqlite3.sqlite_version)"` to check the version Python actually loads, especially on older Linux installations. [Chroma SQLite check](https://github.com/chroma-core/chroma/blob/1.5.9/chromadb/__init__.py)

## Hugging Face models

| Task | Default | Why it fits |
| --- | --- | --- |
| Semantic retrieval | `Qwen/Qwen3-Embedding-0.6B-GGUF`, `Q8_0`, 639 MB, Apache 2.0 | A retrieval-specific multilingual encoder. Use its full 1,024-dimensional vectors and recommended query-side task instruction. Qwen reports 64.64 on MMTEB retrieval for the source model. [Model card and evaluations](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF) · [Files](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/tree/main) |
| Grounded answer generation | `unsloth/Qwen3-4B-Instruct-2507-GGUF`, `Q4_K_M`, 2.50 GB, Apache 2.0 | Qwen's 4B instruction-tuned model generates direct answers without a thinking mode. Qwen reports 83.4 on IFEval for the source model, which is relevant to following the short-answer and fallback instructions. The Unsloth file is a quantized distribution of that model. [Qwen model card and evaluations](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) · [GGUF file](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/blob/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf) |

Publisher benchmarks help shortlist the models. The shipped quantizations still need to pass the workshop's FAQ cases. The two default weight files total about 3.14 GB before runtime, caches, and working memory. Preload them so the cohort can run offline.

If the 4B model is too slow or exceeds available memory on the slowest host machine, evaluate `Qwen/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M` (1.12 GB, Apache 2.0) against the same grounding and fallback cases before selecting it for the cohort. For retrieval, `BAAI/bge-small-en-v1.5` was considered as a smaller English-focused encoder. Qwen's multilingual support and official GGUF keep both model calls in the same local runtime. [Qwen2.5 model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) · [Qwen2.5 GGUF file](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/main/qwen2.5-1.5b-instruct-q4_k_m.gguf) · [BGE model card](https://huggingface.co/BAAI/bge-small-en-v1.5)

## Facilitator preparation

Start Ollama in local-only mode, then preload the selected weights on each workstation before Day 1. These tags select the researched Hugging Face artifacts. [Hugging Face model tags](https://huggingface.co/docs/hub/ollama#custom-quantization)

```sh
ollama pull hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF:Q8_0
ollama pull hf.co/unsloth/Qwen3-4B-Instruct-2507-GGUF:Q4_K_M
ollama list
```

For each validation target, record the OS, architecture, Python and SQLite versions, Ollama version, model tags and digests, and test results. Check response times on the lowest-spec workshop machine with CPU inference available as the baseline and GPU acceleration optional. With internet disconnected, verify a cold-start setup check, the Day 2 ranking, a direct and paraphrased question, and the exact unsupported-answer fallback. Use the same tested model choices throughout the cohort. [Ollama model list and digests](https://docs.ollama.com/api/tags)

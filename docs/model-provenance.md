# Model & Environment Provenance

Recorded 2026-12-07 from the actual working environment.

## Model

| Field | Value |
|---|---|
| Name / tag | `qwen2.5:1.5b` (Qwen2.5-1.5B-Instruct) |
| Served by | Ollama 0.40.21, local endpoint `http://127.0.0.1:11434` |
| Architecture | qwen2 |
| Parameters | 1.5B |
| Quantization | Q4_K_M |
| Context length (model) | 32768 (we cap usage at 4096) |
| Download size | 986 MB |
| **License** | **Apache License 2.0** (confirmed in `ollama show qwen2.5:1.5b`) |
| Model card | https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct |
| Ollama tag | https://ollama.com/library/qwen2.5 |

The 1.5B checkpoint is explicitly Apache-2.0, which is why it was chosen over the
3B tag (separate Qwen license). Only this model was pulled — no benchmarking of
multiple downloads under the deadline.

## Inference settings (`src/config.py`)

- temperature `0.0` (deterministic), `num_ctx` 4096, `num_predict` 700, timeout 120 s.
- Structured outputs via JSON schema (`format=<pydantic schema>`); one repair
  attempt on malformed output, then explicit error.

## Host

| Field | Value |
|---|---|
| OS | macOS 26.5.2 (Darwin 25.5.0), Apple Silicon (arm64) |
| RAM / disk | 16 GB / ~301 GB free |
| Python | 3.12.16 (`~/.local/bin/python3.12`), project-local `.venv` |
| Git | 2.55.0 |

Note: system default Python was 3.14.6; 3.12 was used for dependency wheel
compatibility (Streamlit/Pydantic).

## Resolved package versions (tested)

```
ollama==0.6.5
ddgs==9.16.1
streamlit==1.68.0
pydantic==2.14.4
pydantic-core==2.50.5
pytest==9.2.0
primp==2.0.2        # ddgs HTTP backend
requests==2.34.2
httpx==0.29.0
lxml==6.2.1
certifi==2026.11.20
```

Full freeze reproducible from `requirements.txt`.

## Install commands actually run

```sh
brew install ollama                 # installed ollama 0.40.21 (+ mlx deps)
ollama serve                        # background, 127.0.0.1:11434
ollama pull qwen2.5:1.5b            # 986 MB
python3.12 -m venv .venv
.venv/bin/python -m pip install ollama ddgs streamlit pydantic pytest
```

## Web search runtime

DDGS 9.16.1. The default/`auto` and `duckduckgo` backends returned "No results"
at build time; `google` and `yahoo` worked reliably and are tried first (see
`SEARCH_BACKENDS`). Search content is untrusted data; evidence is snippet-only
(no page fetching in the MVP).

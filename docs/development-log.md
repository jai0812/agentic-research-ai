# Development Log

Session: 2026-12-07 (evening), macOS arm64, developed through Claude Desktop Code.

## Timeline & decisions

1. **Environment inspection.** macOS 26.5.2, Apple Silicon, 16 GB RAM, 301 GB free.
   Default Python was **3.14.6** — too new for reliable Streamlit/Pydantic wheels
   — so used **Python 3.12.16** (`~/.local/bin/python3.12`). Git 2.55.0 present.
   **Ollama was not installed** (no app, binary, service, or brew formula). This
   was the only approval gate.
2. **Approved install.** `brew install ollama` → Ollama 0.40.21 (pulled mlx deps).
   Started `ollama serve` (background, 127.0.0.1:11434). Verified `/api/version`.
3. **Model.** `ollama pull qwen2.5:1.5b` (986 MB). Chosen for the explicit
   **Apache-2.0** license (vs the 3B tag's separate Qwen license). Confirmed
   license + Q4_K_M quantization via `ollama show`.
4. **Venv + deps.** `python3.12 -m venv .venv`; installed `ollama ddgs streamlit
   pydantic pytest`. Resolved versions recorded in `requirements.txt` and
   `docs/model-provenance.md`.
5. **Smoke tests.**
   - LLM: `ollama` chat returned in ~1.0 s. ✓
   - Search: **DDGS default/`auto`/`duckduckgo`/`brave`/`mojeek` returned "No
     results"** at build time. `google` and `yahoo` worked. **Fix:** `search.py`
     tries a prioritized backend list with one retry and logs which backend won.
6. **Implementation.** `config → schemas → llm → search → agent → app.py`.
   Decisions:
   - Roles (planner/writer/critic) = separate prompts/calls to one model.
   - Structured outputs via Pydantic JSON schema + one repair attempt.
   - Critic total summed in **Python**, never trusting model arithmetic.
   - Citation ids validated against the retrieved registry; unknown ids →
     ungrounded. Source URLs rendered from the registry, never from model text.
   - Loop hard-bounded to ≤ 2 search rounds; best **valid** candidate selected
     (tie → earliest).
7. **First real end-to-end run** (list vs tuple): planner → yahoo+google search →
   6 deduped sources → writer → critic 8/10 grounded, 12.5 s. ✓
8. **Tests.** 20 unit tests (mocked LLM + search) — all pass in ~0.5 s.
9. **Evaluation.** Ran `evaluation.evaluate` on 3 questions (baseline + agent),
   wrote real metrics to `results.jsonl`, then added manual factual scores after
   inspecting the answers. Finding: agent factual mean 2.00 vs baseline 0.67;
   agent ~3× slower.
10. **Docs + submission bundle.**

## Errors encountered & fixes

| Error | Fix |
|---|---|
| `ollama: command not found` | `brew install ollama`; added `/opt/homebrew/opt/ollama/bin` to PATH for CLI calls |
| DDGS `DDGSException: No results found` (default/ddg backends) | backend fallback list `google, yahoo, bing, …` + 1 retry in `raw_search` |
| Typo in first `app.py` import (`from src.agent run_agent`) | rewrote the import line correctly |

## Commands (representative, actually executed)

```sh
brew install ollama && ollama serve &
ollama pull qwen2.5:1.5b
python3.12 -m venv .venv
.venv/bin/python -m pip install ollama ddgs streamlit pydantic pytest
.venv/bin/python -m pytest -q                      # 20 passed
.venv/bin/python -m evaluation.evaluate            # wrote results.jsonl
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

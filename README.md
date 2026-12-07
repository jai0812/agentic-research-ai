# Agentic Research AI — Local LLM Research Assistant

**Course Task 3 (5 points).** A working research assistant that takes a question,
searches the **real web**, evaluates the evidence and candidate answers with a
**local** LLM, optionally searches again, and returns the best-supported answer
**with citations**.

All model inference runs **locally** via [Ollama](https://ollama.com) — no hosted
or paid LLM APIs. The internet is used only for live web search.

---

## What it does (task mapping)

| Requirement | Where |
|---|---|
| Planner agent | `src/agent.py` → `plan_queries` |
| Real web search | `src/search.py` (DDGS, live) |
| Answer generation agent | `src/agent.py` → `write_candidate` |
| Critic / evaluation agent | `src/agent.py` → `critique` + `evaluate` |
| Bounded reflection & refinement | `src/agent.py` → `run_agent` (≤ 2 search rounds) |
| Best valid candidate + citations | `src/agent.py` → `_best`, citation validation |
| Baseline (no search) comparison | `src/agent.py` → `run_baseline`; `evaluation/` |
| UI with visible stages | `app.py` (Streamlit) |

**Pattern:** Reflection / Evaluator–Optimizer with explicit tool use. The planner,
writer and critic are **separate prompts and calls to one small local model** —
logical roles, not separate model weights.

## Architecture

```
User question
  → Planner LLM        (1–2 search queries)
  → Web search (DDGS)  (real results, normalized to source ids S1…)
  → Writer LLM         (concise answer, claims cited as [S1])
  → Critic LLM         (score 0–2 on 5 dimensions; total computed in Python)
  → adequate or budget exhausted?
       no  → one targeted follow-up search → merge evidence → re-write/critique
       yes → select best VALID candidate
  → Answer + clickable sources + full execution trace
```

Full diagram and role prompts: [`docs/architecture.md`](docs/architecture.md).

## Screenshot

Capture `presentation/screenshot.png` during the demo (see
[`presentation/demo-checklist.md`](presentation/demo-checklist.md)).

## Stack

- **Python 3.12.16**, project-local `.venv`
- **Model:** `qwen2.5:1.5b` (Qwen2.5-1.5B-Instruct), **Apache 2.0**, Q4_K_M, via Ollama
- `ollama` 0.6.5 · `ddgs` 9.16.1 · `streamlit` 1.68.0 · `pydantic` 2.14.4 · `pytest` 9.2.0
- Custom orchestration (no LangChain/LangGraph — allowed by the assignment)

Exact environment & license: [`docs/model-provenance.md`](docs/model-provenance.md).

## Setup & run (reproducible)

These commands were actually executed on macOS (Apple Silicon). Adapt paths for
your OS (`.venv/bin/python` on macOS/Linux, `.venv\Scripts\python.exe` on Windows).

```sh
# 1. Install and start Ollama, pull the model (~986 MB, one time)
brew install ollama
ollama serve &                 # or: brew services start ollama
ollama pull qwen2.5:1.5b

# 2. Project environment
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

# 3. Tests (mocked — fast, no network)
.venv/bin/python -m pytest -q

# 4. Real end-to-end evaluation (baseline vs agent, writes results.jsonl)
.venv/bin/python -m evaluation.evaluate

# 5. UI
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

## Example (real run, 2026-12-07)

> **Q:** What is the difference between Git merge and Git rebase?
> **Agent (10/10, grounded, 1 round, 12.5s):** "Git merge creates a merge commit,
> while Git rebase re-writes the project history with new commits." — cited to
> Atlassian and git-scm.com.

See [`docs/evaluation.md`](docs/evaluation.md) for all three questions, the
baseline comparison, and honest findings (the grounded agent was more factually
accurate but terser and ~3× slower than the baseline).

## Tests

20 unit tests (mocked LLM + search): dedup, citation validation, exactly-one
follow-up, best-valid-candidate selection, tie-breaking, no-results handling,
malformed-JSON repair, baseline-skips-search. **Mocks are not evidence of live
execution** — the real run is in `evaluation/results.jsonl`.

## Limitations

Small-model reasoning is weak (terse answers), search backends can rate-limit,
evidence is snippet-only (no page fetch in the MVP), critic scores are heuristic
(not verified entailment), valid citation ids do not prove factual support, and
retrieval requires internet. Full list: [`docs/limitations.md`](docs/limitations.md).

## References

- Qwen2.5-1.5B-Instruct — https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- Ollama model — https://ollama.com/library/qwen2.5
- Ollama Python — https://github.com/ollama/ollama-python
- DDGS — https://pypi.org/project/ddgs/
- Streamlit — https://docs.streamlit.io/ · Pydantic — https://docs.pydantic.dev/
- Evaluator–Optimizer pattern — https://www.anthropic.com/research/building-effective-agents

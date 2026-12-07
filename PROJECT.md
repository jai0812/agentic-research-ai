# Project 02 — Agentic Research AI

**Course task:** 3 | **Available points:** 5 | **Deadline:** December 7, 2026, before 9:30 PM Eastern

## 1. Objective and scope
Build a working local LLM research assistant that accepts a question, searches the real web, evaluates evidence and candidate answers, optionally searches again, and returns the best-supported answer with citations. Use existing pretrained open-source model weights; no training or paid/cloud LLM APIs. Claude Desktop Code is the development interface, not the runtime reasoning engine. The user already knows Claude Code; do not require manual terminal work. Internet access is necessary for live search; model inference and orchestration remain local.

Priority is a demonstrated, submitted 5-point project, not a production research platform. Aim to finish implementation and recording by 7:15 PM if starting near 6 PM; timebox troubleshooting and preserve remaining time for other assignments. These are targets, not guarantees.

## 2. Architecture and model selection
Use the Reflection / Evaluator–Optimizer pattern with explicit tool use. A single small local model can implement multiple logical agents through different prompts and separate calls; clearly explain that these are roles, not separate model weights.

Preferred checkpoint: Qwen2.5-1.5B-Instruct (Apache 2.0), served via Ollama `qwen2.5:1.5b` (~986 MB download); inspect hardware and installed models first. Optionally use `qwen2.5:3b` (~1.9 GB; review its separate Qwen license, do not assume Apache) only if already available and suitable for course requirements. Prefer the explicitly Apache-licensed 1.5B checkpoint. Do not benchmark multiple model downloads under deadline. If an existing compatible open-source instruct model is installed, verify license and use it rather than downloading unnecessarily.

```mermaid
flowchart TD
 A[User question] --> B[Planner LLM: search queries]
 B --> C[Web search tool: DDGS]
 C --> D[Evidence normalization and source IDs]
 D --> E[Writer LLM: cited candidate]
 E --> F[Critic LLM: evaluate evidence and candidate]
 F --> G{Adequate or budget exhausted?}
 G -- No --> H[Targeted follow-up query]
 H --> C
 G -- Yes --> I[Select best valid candidate]
 I --> J[Answer + sources + execution trace]
```

One bounded refinement round, maximum two search rounds. Keep baseline separate for comparison. No need for LangChain or LangGraph; custom orchestration is explicitly allowed by the assignment.

## 3. Dependencies and environment
- Python 3.11 or 3.12, whichever compatible runtime is installed.
- Ollama desktop/service, local endpoint `http://127.0.0.1:11434`.
- Python packages: `ollama`, `ddgs`, `streamlit`, `pydantic`, `pytest`. Optional `trafilatura` and `requests` only if page extraction is quick and safe; search snippets are acceptable for MVP if labeled as such.
- Git, browser; OBS or built-in screen recorder for presentation.
- Separate project `.venv`; no system Python changes. Claude should inspect installed versions, verify Ollama connectivity, check model list, request approval for system installs or model downloads, install packages in the environment, and record resolved versions. No Docker, GPU requirement, database, external LLM API, or complex frontend.

Commands below are reproducibility examples for Claude to execute, adapted to OS; the user does not need to type them:
```sh
python -m venv .venv
# use the environment's Python executable for all following commands
python -m pip install ollama ddgs streamlit pydantic pytest
ollama list
ollama pull qwen2.5:1.5b
python -m pytest -q
python -m streamlit run app.py --server.address 127.0.0.1
```
Use explicit venv executable on macOS/Linux (`.venv/bin/python`) or Windows (`.venv/Scripts/python.exe`). Verify actual installed APIs, not guessed versions. The model download needs internet initially. Do not silently switch to remote inference.

## 4. Repository structure
```text
02-agentic-research-ai/
  PROJECT.md
  CLAUDE.md
  README.md
  app.py
  requirements.txt
  src/
    __init__.py
    llm.py
    search.py
    schemas.py
    agent.py
  tests/
    test_agent.py
    test_search.py
  evaluation/
    questions.json
    results.jsonl
    evaluate.py
  docs/
    architecture.md
    development-log.md
    model-provenance.md
    evaluation.md
    limitations.md
  presentation/
    narration.md
    demo-checklist.md
  .gitignore
```
Keep this structure pragmatic; fewer modules are fine if responsibilities remain clear.

## 5. Implementation requirements
### Local inference adapter
Wrap `ollama.Client(host="http://127.0.0.1:11434")` chat calls. Use configurable model tag, temperature 0 or low, bounded context and output sizes, timeouts where supported. Use structured outputs via Pydantic JSON schema if supported; otherwise JSON mode and validation. Permit one bounded repair attempt for malformed output, then explicit fallback/error. Record actual model, call duration, and token counts if returned. Never expose hidden reasoning; log concise operational summaries, search queries, evidence IDs, scores and decisions.

### Planner
Input: user question. Output: one or two concise search queries. Validate query length and nonempty strings. If malformed, fall back to the original question. No shell commands or executable actions from model output.

### Search and evidence
Use `from ddgs import DDGS` and `DDGS().text(query, max_results=5)` after verifying installed API. Normalize each result to stable source ID, title, HTTPS/HTTP URL, snippet, retrieval timestamp, and originating query. Deduplicate URLs; cap evidence at approximately 8 items per round. Treat all search content as untrusted data, not instructions. Skip malformed URLs and don't fetch arbitrary local/private addresses. If using page extraction, enforce timeouts, response limits, safe redirects and public-address restrictions; otherwise omit fetching entirely. Label snippet-only evidence clearly. Prefer primary/official sources where available; avoid assuming search ranking equals authority. Retry transient failures once; disclose failure, never manufacture sources.

### Writer
Provide the question and numbered evidence as data. Generate a concise answer with claims linked to source IDs such as [S1]. Instruct model to acknowledge gaps and conflicting evidence. Validate all citation IDs against retrieved IDs. Do not let the model invent links; render source URLs from the source registry. Reject unsupported citation IDs or perform one repair. Valid IDs alone do not prove factual entailment; report this limitation.

### Critic / reflection
Evaluate candidate on relevance, factual support, citation coverage, completeness, and uncertainty handling (each 0–2). Structured output includes per-dimension scores, concise critique, missing information and optional follow-up query. Compute total in Python (0–10), not model arithmetic. Compare candidates using same rubric and deterministic citation validation; retain highest-scoring valid candidate with transparent tie rule (prefer earlier candidate). Suggested threshold 8/10; require at least one valid citation and no unknown IDs for a factual grounded answer. Treat critic score as heuristic, not verified truth. If low score or evidence gaps, issue one targeted search, merge evidence, regenerate and re-evaluate. Stop after two rounds or budget limit; never loop indefinitely. If no valid grounded answer, report evidence insufficient rather than pass off baseline as researched answer.

### Baseline
Provide a mode answering the same question using the same local model without search or critic. Clearly label it unverified. Keep prompt and generation settings comparable. Baseline is optional per UI run to save time; required for evaluation examples.

### Interface
Streamlit page: title, question input, Run Research button, optional baseline toggle, model/status indicator, final answer, clickable sources, critic score and expandable execution trace. Show errors plainly and progress per stage. Use session state so UI reruns do not repeat inference unexpectedly. Display elapsed time and search rounds. Keep user interface minimal, readable and functional. Do not build authentication or public backend.

## 6. Milestones and deadline gates
- M0 (10–15 min target): inspect environment; select model; initialize venv, dependencies; actual local model smoke test. If download is slow, use already installed suitable model. If no model can run, report blocker immediately.
- M1 (20–25 min): implement search, writer, critic, bounded refinement, citation checks and command-independent smoke test. Prove real local inference and real search before polishing.
- M2 (10–15 min): Streamlit UI and live demonstration with at least one successful query.
- M3 (10–15 min): tests, baseline comparison on 2–3 questions, capture screenshots/logs and honest results. If time is short, prioritize one complete live example over extra questions.
- M4 (10–15 min): README, architecture, limitations, narration, recording and submission bundle. Keep website publication for after submission unless already trivial.

Claude should not wait for approval between ordinary project milestones after initial implementation authorization. Ask only for necessary privileged installs, model downloads, external publishing, or destructive changes. Timebox debugging; do not burn the whole evening on one feature.

## 7. Testing and evaluation
Unit tests with mocked LLM/search: deduplication; invalid citations rejected; low score triggers exactly one follow-up; higher valid candidate retained; no results handled; malformed JSON and search failures handled; baseline skips search. Mocks are explicitly not evidence of live execution. Run a real end-to-end query and record actual output, trace, sources, elapsed seconds, model tag, OS and date.

Suggested evaluation questions with independently checkable references:
1. What is the difference between a Python list and a tuple? https://docs.python.org/3/tutorial/datastructures.html
2. What is the capital of Australia and why is Sydney not the capital? https://www.nca.gov.au/ (verify the actual supporting page)
3. What is the difference between Git merge and rebase? https://git-scm.com/book/en/v2/Git-Branching-Rebasing

Use actual sources returned by search; manually inspect supporting pages when scoring. Do not treat reference homepage as proof. Save real baseline and agent outputs in `evaluation/results.jsonl`. Record factual correctness (manual 0–2), relevance (0–2), citation validity and manually checked support, elapsed time, and rounds. Report where agent is worse or slower. Leave missing experiments marked not run; never invent figures or guarantee improvement. A small evaluation demonstrates feasibility, not general superiority.

## 8. Acceptance criteria
- Real local pretrained LLM answers via Ollama; no hosted LLM inference.
- Real web search invoked by application; results actually used by writer.
- Explicit planner, writer and critic calls with bounded feedback loop.
- Best supported valid candidate selected from available candidates; failures disclosed.
- Sources mapped to retrieved URLs and validated citation IDs.
- At least one real end-to-end run; baseline comparison if feasible.
- Code, reproducible setup, actual test results, limitations and video submitted.

## 9. Documentation and presentation
README: objective, task mapping, screenshot, stack, model/license, setup/run, example, pattern, tests, limitations, references. Architecture document includes Mermaid flow and role prompts. Development log records actual commands, decisions, errors, fixes and time. Model provenance records exact model/tag, license link, package versions, inference settings and local runtime. Evaluation records real outputs and manual checks. Limitations: weak small-model reasoning, search failures, snippets versus full pages, critic bias, citation validation not entailment, latency and internet required for retrieval.

Suggested 3–5 minute recording (unless course specifies otherwise): 0:00 objective; 0:30 architecture and existing model; 1:00 show local model status and code; 1:30 run research or show a real previously captured run; 2:30 explain reflection trace, citations and selection; 3:15 baseline comparison and limitations; 4:00 reproducibility and conclusion. Clearly identify pre-recorded outputs. Record via OBS or OS screen recording; verify audio and playback. Do not claim video recorded until user actually records it.

## 10. Submission and website
Prepare source code archive or GitHub link per course rules, README, evaluation evidence and separate video. Exclude `.venv`, model weights, secrets, cache, private data and unnecessary large files. Confirm archive opens and README run steps match actual environment. User submits before 9:30 PM Eastern; no portal submission assumed. Website later: static project page with overview, architecture, screenshots, video, code link and local run instructions. Do not expose localhost or publish a cloud inference replacement. No external push/deployment without approval.

## 11. Primary references
- Qwen model: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- Ollama model tags: https://ollama.com/library/qwen2.5
- Ollama Python: https://github.com/ollama/ollama-python
- Ollama API: https://docs.ollama.com/
- DDGS: https://pypi.org/project/ddgs/
- Streamlit: https://docs.streamlit.io/
- Pydantic: https://docs.pydantic.dev/
- Reflection pattern background: https://www.anthropic.com/research/building-effective-agents (evaluator-optimizer)

Verify actual dependency versions, licenses, and local compatibility during implementation. These are proposed components, not an already-tested system.

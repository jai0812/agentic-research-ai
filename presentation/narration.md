# Presentation Narration (~3–5 minutes)

Delivery notes: screen-record with QuickTime or OBS, 127.0.0.1 only, keep the
execution-trace expander open during the live run. Timings are a guide.

---

**0:00 — Objective (what & why)**
> "This is a local agentic research assistant for Task 3. You ask a question; it
> plans search queries, searches the real web, writes a cited answer, critiques
> itself, optionally searches again, and returns the best-supported answer with
> citations. Crucially, **all LLM inference runs locally** via Ollama — no cloud
> or paid APIs. Only web search uses the internet."

**0:30 — Architecture & pattern**
> "It uses the Reflection / Evaluator–Optimizer pattern. One small local model,
> Qwen2.5-1.5B — Apache-2.0 licensed — plays three roles through separate
> prompts: planner, writer, and critic. These are roles, not three models. The
> loop is hard-bounded: at most two search rounds, so it can never spin forever."
> *(show `docs/architecture.md` Mermaid diagram)*

**1:00 — Local model status & code**
> "Here's the model running locally." *(show sidebar 'Ollama up · qwen2.5:1.5b',
> or `ollama list` in a terminal)* "The orchestration is plain Python in
> `src/agent.py` — no LangChain. The critic's score is summed in Python, and
> every citation id is validated against the real retrieved sources."

**1:30 — Live run (or a captured run)**
> "Let's run: *What is the difference between Git merge and Git rebase?*"
> *(click Run Research)* "Watch the stages: planner queries, the search backend
> and how many results, evidence normalized into sources S1…Sn, then the critic
> score." *(answer appears)*

**2:30 — Reflection trace, citations, selection**
> "The answer cites sources as clickable links — these URLs come from the
> evidence registry, never invented by the model. The critic scored this 10/10
> and marked it grounded: at least one valid citation, no unknown ids. If the
> score had been below 8, it would have run one targeted follow-up search and
> kept the higher-scoring valid candidate."

**3:15 — Baseline comparison & limitations**
> "Here's the honest part. With the baseline toggle — same model, no search — the
> answers are longer but contain real errors. For *capital of Australia*, the
> baseline claimed Sydney had been the capital and misplaced the Royal Exhibition
> Building; the grounded agent got it right and cited it. Across three questions,
> manual factual accuracy was 2.0 out of 2 for the agent versus 0.67 for the
> baseline — but the agent is about three times slower, and its answers are
> terser. The critic is also over-generous, so I treat its scores as heuristics,
> not truth."

**4:00 — Reproducibility & conclusion**
> "Everything is reproducible from the README: install Ollama, pull the model,
> create the venv, `pytest` (20 tests pass), run the evaluation, launch the UI.
> Real metrics are saved in `evaluation/results.jsonl`. So: a working local
> agentic pipeline with real search, real local inference, validated citations,
> a bounded reflection loop, and an honest baseline comparison."

---

**If search is rate-limited during recording:** say so, and show a previously
captured run from `evaluation/results.jsonl`. Clearly state it is pre-recorded.
Never present a mock as a live result.

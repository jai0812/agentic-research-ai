# Demo & Recording Checklist

## Before recording
- [ ] Ollama running: `ollama list` shows `qwen2.5:1.5b`. If not: `ollama serve &`.
- [ ] Internet connected (search is live).
- [ ] Launch UI: `.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1`
- [ ] Sidebar shows **"Ollama up · qwen2.5:1.5b"** (green).
- [ ] Tests green (optional on-camera): `.venv/bin/python -m pytest -q` → 20 passed.
- [ ] Screen recorder ready (QuickTime / OBS); **audio levels checked**.
- [ ] Close noisy/unrelated windows; browser at 127.0.0.1 only.

## Capture the README screenshot
- [ ] Run one question, then screenshot the result (answer + sources + score).
- [ ] Save as `presentation/screenshot.png` and confirm it renders in the README.

## During the demo (follow `narration.md`)
- [ ] Objective → architecture (show Mermaid) → local model status.
- [ ] Live run of a question (keep the **Execution trace** expander open).
- [ ] Point out: planner queries, search backend, sources S1…, critic score,
      grounded flag, clickable citations.
- [ ] Toggle **baseline**, re-run, contrast accuracy vs verbosity vs speed.
- [ ] State limitations plainly (critic heuristic, snippet-only, latency).
- [ ] Reproducibility: README steps + `evaluation/results.jsonl`.

## Fallback
- [ ] If search rate-limits live: show a captured run from `results.jsonl` and
      **say it is pre-recorded**. Never present a mock as live.

## After recording
- [ ] Watch the playback end-to-end; confirm audio + screen are clear.
- [ ] Length within 3–5 min (or course spec).
- [ ] This recording is a **separate action** — not done until you actually record it.

## Submission (separate action)
- [ ] `make_submission.sh` produced `agentic-research-ai-submission.zip`.
- [ ] Unzip it somewhere clean and confirm: no `.venv`, no model weights, no logs;
      README steps match; `pytest` still passes from the unzipped copy.
- [ ] Submit code + `results.jsonl` + video before **9:30 PM Eastern**.

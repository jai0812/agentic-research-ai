"""Baseline vs. grounded-agent evaluation on a small question set.

Runs each question twice against the SAME local model: once as a no-search
baseline, once through the full agent. Records REAL outputs, critic score,
search rounds, elapsed seconds, model tag, OS and date to results.jsonl.

Automatic fields are captured here. Factual-correctness, relevance, and manual
citation-support checks (0-2) must be filled by a human after inspecting the
actual source pages — they are left as null so nothing is fabricated.

Run:  .venv/bin/python -m evaluation.evaluate
"""
from __future__ import annotations

import json
import platform
import time
from datetime import date
from pathlib import Path

from src import config
from src.agent import run_agent, run_baseline
from src.llm import LLMClient

HERE = Path(__file__).parent
QUESTIONS = json.loads((HERE / "questions.json").read_text())
OUT = HERE / "results.jsonl"


def main() -> None:
    llm = LLMClient()
    env = {
        "model": config.MODEL_TAG,
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "date": date.today().isoformat(),
    }
    records = []
    for q in QUESTIONS:
        print(f"\n=== {q['id']}: {q['question']}")

        t0 = time.time()
        baseline = run_baseline(llm, q["question"])
        baseline_elapsed = round(time.time() - t0, 2)
        print(f"  baseline ({baseline_elapsed}s): {baseline[:80]!r}")

        result = run_agent(q["question"], llm=llm, progress=lambda m: print("   ·", m))
        print(f"  agent: score={result.score}/10 grounded={result.grounded} "
              f"rounds={result.rounds} {result.elapsed_seconds}s")

        records.append({
            **env,
            "id": q["id"],
            "question": q["question"],
            "reference": q["reference"],
            "baseline": {
                "answer": baseline,
                "elapsed_seconds": baseline_elapsed,
                "searched": False,
            },
            "agent": {
                "answer": result.answer,
                "grounded": result.grounded,
                "critic_score": result.score,
                "rounds": result.rounds,
                "elapsed_seconds": result.elapsed_seconds,
                "sources": [{"id": s.id, "url": s.url, "title": s.title}
                            for s in result.sources],
                "note": result.note,
            },
            # --- manual checks: fill by inspecting the real source pages ---
            "manual": {
                "baseline_factual_0_2": None,
                "agent_factual_0_2": None,
                "agent_relevance_0_2": None,
                "citations_support_checked": None,
                "reviewer": None,
                "comment": "",
            },
        })

    OUT.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n")
    print(f"\nWrote {len(records)} records -> {OUT}")


if __name__ == "__main__":
    main()

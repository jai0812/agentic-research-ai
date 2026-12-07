"""Streamlit UI for the local Agentic Research AI.

Minimal, readable, functional: question input, Run Research, optional baseline
toggle, model/status indicator, live per-stage progress, final cited answer with
clickable sources, critic score, elapsed time, search rounds, and an expandable
execution trace. Session state prevents accidental re-inference on reruns.

Run:  .venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
"""
from __future__ import annotations

import re

import streamlit as st

from src import config
from src.agent import run_agent, run_baseline
from src.llm import LLMClient, LLMError, ping

CITE_RE = re.compile(r"\[(S\d+)\]")

st.set_page_config(page_title="Agentic Research AI", page_icon="🔎", layout="centered")


def link_citations(answer: str, sources) -> str:
    """Turn [S1] markers into markdown links rendered from the source registry."""
    reg = {s.id: s.url for s in sources}

    def repl(m):
        sid = m.group(1)
        url = reg.get(sid)
        return f"[[{sid}]]({url})" if url else f"[{sid}]"

    return CITE_RE.sub(repl, answer)


# --- Sidebar: status + controls -------------------------------------------
st.sidebar.header("Local model status")
status = ping()
if status.get("reachable") and status.get("model_available"):
    st.sidebar.success(f"Ollama up · {config.MODEL_TAG}")
elif status.get("reachable"):
    st.sidebar.warning(
        f"Ollama reachable but {config.MODEL_TAG} not found.\n\n"
        f"Models: {status.get('models')}"
    )
else:
    st.sidebar.error(
        "Ollama not reachable at "
        f"{config.OLLAMA_HOST}.\nStart it with `ollama serve`."
    )
st.sidebar.caption(
    f"Pattern: Reflection / Evaluator–Optimizer\n\n"
    f"Budgets: ≤{config.MAX_SEARCH_ROUNDS} search rounds, "
    f"threshold {config.SCORE_THRESHOLD}/10, temp {config.TEMPERATURE}"
)
run_baseline_too = st.sidebar.checkbox("Also run baseline (no search)", value=False)

# --- Main ------------------------------------------------------------------
st.title("🔎 Agentic Research AI")
st.caption(
    "A local LLM research assistant: planner → web search → writer → critic → "
    "bounded refinement → best cited answer. Inference runs locally via Ollama; "
    "web search is live."
)

question = st.text_input(
    "Research question",
    value=st.session_state.get("question", ""),
    placeholder="e.g. What is the difference between Git merge and rebase?",
)

if st.button("Run Research", type="primary", disabled=not question.strip()):
    if not status.get("reachable"):
        st.error("Cannot run: local model server is not reachable.")
    else:
        st.session_state["question"] = question
        llm = LLMClient()
        stage = st.status("Running agent…", expanded=True)
        lines: list[str] = []

        def progress(msg: str) -> None:
            lines.append(msg)
            stage.write(f"• {msg}")

        try:
            result = run_agent(question, llm=llm, progress=progress)
            stage.update(label="Agent finished", state="complete", expanded=False)
            st.session_state["result"] = result
        except LLMError as exc:
            stage.update(label="Agent failed", state="error")
            st.error(f"Local inference error: {exc}")
            st.stop()

        if run_baseline_too:
            with st.spinner("Running baseline (no search)…"):
                try:
                    st.session_state["baseline"] = run_baseline(llm, question)
                except LLMError as exc:
                    st.session_state["baseline"] = f"(baseline failed: {exc})"
        else:
            st.session_state.pop("baseline", None)

# --- Render stored result --------------------------------------------------
result = st.session_state.get("result")
if result and result.question == st.session_state.get("question"):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Critic score", f"{result.score}/{result.max_score}")
    c2.metric("Grounded", "yes" if result.grounded else "no")
    c3.metric("Search rounds", result.rounds)
    c4.metric("Elapsed", f"{result.elapsed_seconds:.1f}s")

    if not result.grounded:
        st.warning(
            "This answer is **not grounded** in validated citations — treat it as "
            "unverified. " + (result.note or "")
        )

    st.subheader("Answer")
    st.markdown(link_citations(result.answer, result.sources))

    if result.sources:
        st.subheader(f"Sources ({len(result.sources)})")
        for s in result.sources:
            title = s.title or s.url
            st.markdown(f"**[{s.id}]** [{title}]({s.url})")
            if s.snippet:
                st.caption((s.snippet[:240] + "…") if len(s.snippet) > 240 else s.snippet)

    baseline = st.session_state.get("baseline")
    if baseline:
        st.subheader("Baseline (no search, unverified)")
        st.info(baseline)

    with st.expander("Execution trace"):
        st.code("\n".join(result.trace) or "(no trace)", language="text")
    with st.expander("Per-call model stats"):
        st.caption(
            "Citation ids are validated in Python against retrieved evidence. "
            "Critic scores are heuristic signals, not verified truth."
        )

st.caption(f"Model: {config.MODEL_TAG} · local Ollama · snippet-only evidence (MVP).")

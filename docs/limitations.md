# Limitations

Honest constraints of this project. None are hidden in the demo.

1. **Weak small-model reasoning.** `qwen2.5:1.5b` is tiny. Answers are often
   correct but terse and under-complete (see evaluation q1). It is not a
   substitute for a large model's depth.
2. **Critic is heuristic, not ground truth.** The critic is the same 1.5B model
   scoring itself. It is over-generous (q1 scored 8/10 for a one-line answer).
   Scores guide the loop; they do **not** certify correctness.
3. **Valid citations ≠ factual entailment.** We validate that cited ids exist in
   the retrieved evidence and reject unknown ids. We do **not** verify that the
   cited source actually supports the specific claim. A human must check support.
4. **Snippet-only evidence (MVP).** We use search-result snippets, not full page
   text. Snippets can be truncated or out of date. Page fetching was intentionally
   omitted to keep the MVP safe and fast; it is labelled as such in the UI.
5. **Search fragility.** DDGS backends rate-limit and change. The default and
   DuckDuckGo backends returned nothing at build time; the code falls back across
   `google, yahoo, bing, …` and retries once, but a search outage will produce an
   explicit "evidence insufficient" result rather than a fabricated answer.
6. **Latency.** The agent is ~3× slower than the baseline (real search + 3 LLM
   calls). Acceptable for research, not for interactive chat.
7. **Internet required for retrieval.** Only inference is local; search needs the
   network. Offline, the agent reports insufficient evidence.
8. **Ranking ≠ authority.** We prefer/record sources but do not assume the
   top-ranked result is authoritative; the human reviewer judges sources.
9. **Determinism caveat.** Temperature 0 makes inference near-deterministic, but
   live search results change over time, so runs are not bit-for-bit reproducible.
10. **Small evaluation.** 3 questions demonstrate feasibility, not general
    superiority; results may not generalize.

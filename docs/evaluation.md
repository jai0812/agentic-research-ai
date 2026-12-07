# Evaluation

Real baseline-vs-agent comparison run on **2026-12-07**, macOS arm64, model
`qwen2.5:1.5b`. Raw records: [`../evaluation/results.jsonl`](../evaluation/results.jsonl).
Reproduce with `.venv/bin/python -m evaluation.evaluate`.

- **Baseline** = same local model, no search, no critic (clearly unverified).
- **Agent** = full planner → search → writer → critic → refinement pipeline.
- Factual scores (0–2) are a manual assessment of the actual answers against the
  reference material (`reviewer: assistant-inspection`); the student should
  confirm against the live source pages before relying on them.

## Automatic metrics (measured)

| Q | Agent critic | Grounded | Rounds | Agent time | Baseline time |
|---|---|---|---|---|---|
| q1 list vs tuple | 8/10 | yes | 1 | 5.78 s | 3.29 s |
| q2 capital of Australia | 8/10 | yes | 1 | 10.39 s | 1.21 s |
| q3 merge vs rebase | 10/10 | yes | 1 | 12.53 s | 4.84 s |

## Manual factual accuracy (0–2)

| Q | Baseline | Agent |
|---|---|---|
| q1 | 1 | 2 |
| q2 | 0 | 2 |
| q3 | 1 | 2 |
| **mean** | **0.67** | **2.00** |

Mean latency: **baseline 3.11 s**, **agent 9.57 s**.

## Findings (honest)

1. **Grounding improved factual accuracy** on this small set (0.67 → 2.00 mean).
   The clearest case is **q2**: the baseline fabricated that Sydney had been the
   national capital (it never was — Melbourne was interim 1901–1927) and placed
   the Royal Exhibition Building in Sydney (it is in Melbourne). The grounded
   agent correctly gave Canberra, federation 1901, and the Melbourne–Sydney
   compromise, cited to Wikipedia/Britannica.
2. **The agent is terser.** The 1.5B model produces short grounded answers
   (often one sentence), so it scores lower on *completeness* even when correct.
   The verbose baseline "looks" more thorough while being less reliable.
3. **The agent is ~3× slower** (9.57 s vs 3.11 s mean) — the cost of real search
   plus three LLM calls. This is a genuine trade-off, not a free win.
4. **Critic scores are over-generous.** q1's agent answer covered only mutability
   yet the critic gave 8/10. This confirms the documented limitation: critic
   scores are heuristic signals, **not** verified ground truth or entailment.
5. All three questions were answered in a single round — the refinement loop was
   available but not needed here. The exactly-one-follow-up behaviour is covered
   by the unit test `test_low_score_triggers_exactly_one_followup`.

## Scope

This is a small feasibility evaluation (3 questions), not evidence of general
superiority. It demonstrates that the pipeline runs end-to-end on real search and
real local inference, and that grounding measurably reduced fabrication here.

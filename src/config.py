"""Central configuration and bounded budgets.

All limits are enforced so the agent can never loop indefinitely or produce
unbounded output. Values are deliberately conservative for a 1.5B local model.
"""
from __future__ import annotations

# --- Local inference -------------------------------------------------------
OLLAMA_HOST = "http://127.0.0.1:11434"
MODEL_TAG = "qwen2.5:1.5b"          # Apache-2.0 instruct checkpoint
TEMPERATURE = 0.0                    # deterministic for reproducibility
NUM_CTX = 4096                       # bounded context window
NUM_PREDICT = 700                    # bounded output tokens per call
REQUEST_TIMEOUT = 120                # seconds, per LLM call

# --- Search ----------------------------------------------------------------
# Backends tried in order; first one returning results wins. duckduckgo/brave
# are frequently rate-limited, so more reliable engines are listed first.
SEARCH_BACKENDS = ["google", "yahoo", "bing", "duckduckgo", "brave", "mojeek"]
MAX_RESULTS_PER_QUERY = 5
MAX_EVIDENCE_PER_ROUND = 8           # cap evidence items per round
SEARCH_RETRY = 1                     # retry transient failures once
SEARCH_TIMEOUT = 20                  # seconds

# --- Agent loop budgets ----------------------------------------------------
MAX_SEARCH_ROUNDS = 2                # initial + at most one follow-up
MAX_LLM_REPAIRS = 1                  # one repair attempt for malformed JSON
SCORE_THRESHOLD = 8                  # critic total (0-10) considered adequate
MAX_PLANNER_QUERIES = 2

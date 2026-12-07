"""Agentic Research AI — local LLM research assistant.

Roles (planner, writer, critic) are implemented as separate prompts/calls to a
single small local model served by Ollama. They are logical agents, not
separate model weights.
"""

__all__ = ["schemas", "llm", "search", "agent", "config"]

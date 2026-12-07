"""Local inference adapter around the Ollama Python client.

Wraps `ollama.Client` chat calls with:
  * configurable model tag, low temperature, bounded context/output,
  * optional structured (JSON-schema) outputs validated with Pydantic,
  * one bounded repair attempt for malformed output, then an explicit error,
  * concise operational logging (duration, token counts) — never hidden
    chain-of-thought.
"""
from __future__ import annotations

import json
import time
from typing import List, Optional, Tuple, Type, TypeVar

from ollama import Client
from pydantic import BaseModel, ValidationError

from . import config

T = TypeVar("T", bound=BaseModel)


class LLMError(RuntimeError):
    """Raised when the local model cannot be reached or returns unusable output."""


class CallStats(BaseModel):
    role: str
    duration_s: float
    prompt_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    repaired: bool = False


class LLMClient:
    def __init__(
        self,
        host: str = config.OLLAMA_HOST,
        model: str = config.MODEL_TAG,
        temperature: float = config.TEMPERATURE,
    ) -> None:
        self.host = host
        self.model = model
        self.temperature = temperature
        self._client = Client(host=host)
        self.stats: List[CallStats] = []

    # -- low level ---------------------------------------------------------
    def _options(self) -> dict:
        return {
            "temperature": self.temperature,
            "num_ctx": config.NUM_CTX,
            "num_predict": config.NUM_PREDICT,
        }

    def _chat(self, messages: list, fmt=None) -> Tuple[str, dict]:
        try:
            resp = self._client.chat(
                model=self.model,
                messages=messages,
                options=self._options(),
                format=fmt,
            )
        except Exception as exc:  # network / model errors
            raise LLMError(f"Ollama call failed: {exc}") from exc
        content = resp["message"]["content"]
        meta = {
            "prompt_tokens": resp.get("prompt_eval_count"),
            "output_tokens": resp.get("eval_count"),
        }
        return content, meta

    # -- plain text --------------------------------------------------------
    def generate_text(self, system: str, user: str, role: str = "text") -> str:
        t0 = time.time()
        content, meta = self._chat(
            [{"role": "system", "content": system}, {"role": "user", "content": user}]
        )
        self.stats.append(
            CallStats(
                role=role,
                duration_s=round(time.time() - t0, 2),
                prompt_tokens=meta["prompt_tokens"],
                output_tokens=meta["output_tokens"],
            )
        )
        return content.strip()

    # -- structured JSON ---------------------------------------------------
    def generate_structured(
        self, system: str, user: str, schema: Type[T], role: str = "structured"
    ) -> T:
        """Return a validated instance of `schema`, with one repair attempt."""
        fmt = schema.model_json_schema()
        t0 = time.time()
        content, meta = self._chat(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            fmt=fmt,
        )
        parsed, err = self._try_parse(content, schema)
        repaired = False
        if parsed is None:
            # one bounded repair attempt
            repaired = True
            repair_user = (
                f"{user}\n\nYour previous reply could not be parsed ({err}). "
                "Return ONLY valid JSON that matches the schema. No prose."
            )
            content, meta = self._chat(
                [
                    {"role": "system", "content": system},
                    {"role": "user", "content": repair_user},
                ],
                fmt=fmt,
            )
            parsed, err = self._try_parse(content, schema)

        self.stats.append(
            CallStats(
                role=role,
                duration_s=round(time.time() - t0, 2),
                prompt_tokens=meta["prompt_tokens"],
                output_tokens=meta["output_tokens"],
                repaired=repaired,
            )
        )
        if parsed is None:
            raise LLMError(f"{role}: could not obtain valid structured output ({err})")
        return parsed

    @staticmethod
    def _try_parse(content: str, schema: Type[T]) -> Tuple[Optional[T], str]:
        raw = (content or "").strip()
        # tolerate accidental code fences
        if raw.startswith("```"):
            raw = raw.strip("`")
            if raw.lower().startswith("json"):
                raw = raw[4:]
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            # last resort: slice the first {...} block
            s, e = raw.find("{"), raw.rfind("}")
            if s != -1 and e != -1 and e > s:
                try:
                    data = json.loads(raw[s : e + 1])
                except json.JSONDecodeError:
                    return None, f"json: {exc}"
            else:
                return None, f"json: {exc}"
        try:
            return schema.model_validate(data), ""
        except ValidationError as exc:
            return None, f"schema: {exc}"


def ping(host: str = config.OLLAMA_HOST, model: str = config.MODEL_TAG) -> dict:
    """Return liveness/model info for the status indicator. Never raises."""
    info = {"host": host, "model": model, "reachable": False, "model_available": False}
    try:
        client = Client(host=host)
        tags = client.list()
        info["reachable"] = True
        names = [m.get("model") or m.get("name") for m in tags.get("models", [])]
        info["models"] = names
        info["model_available"] = any(
            (n or "").startswith(model.split(":")[0]) and model in (n or "")
            for n in names
        ) or model in names
    except Exception as exc:  # pragma: no cover - environment dependent
        info["error"] = str(exc)
    return info

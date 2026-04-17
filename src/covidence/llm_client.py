"""Thin OpenAI-compatible client aimed at a local llama.cpp server.

Supports structured output via response_format=json_schema when available.
"""
from __future__ import annotations

import argparse
import json
import time
from typing import Any, Optional

import httpx

from .config import settings


class LLMClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None,
    ):
        self.base_url = (base_url or settings.llm_base_url).rstrip("/")
        self.model = model or settings.llm_model
        self.timeout = timeout or settings.llm_timeout
        self._client = httpx.Client(timeout=self.timeout)

    def list_models(self) -> list[str]:
        r = self._client.get(f"{self.base_url}/v1/models")
        r.raise_for_status()
        return [m["id"] for m in r.json().get("data", [])]

    def chat(
        self,
        messages: list[dict[str, str]],
        json_schema: Optional[dict[str, Any]] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        enable_thinking: bool = False,
    ) -> dict:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": settings.llm_temperature if temperature is None else temperature,
            "max_tokens": settings.llm_max_tokens if max_tokens is None else max_tokens,
            # Qwen3.x is a thinking model by default; silent "reasoning_content"
            # consumes the token budget before any visible content is emitted.
            # For structured extraction we disable it.
            "chat_template_kwargs": {"enable_thinking": enable_thinking},
        }
        if json_schema is not None:
            # llama.cpp native schema-guided decoding (GBNF under the hood).
            payload["response_format"] = {"type": "json_object", "schema": json_schema}

        t0 = time.perf_counter()
        r = self._client.post(f"{self.base_url}/v1/chat/completions", json=payload)
        dt = time.perf_counter() - t0
        r.raise_for_status()
        data = r.json()
        data["_latency_s"] = dt
        return data

    @staticmethod
    def extract_content(response: dict) -> str:
        return response["choices"][0]["message"]["content"]


def _smoke() -> None:
    client = LLMClient()
    print("Models:", client.list_models())
    resp = client.chat(
        messages=[
            {"role": "system", "content": "Respond only with valid JSON."},
            {"role": "user", "content": 'Return {"ok": true}'},
        ],
        json_schema={
            "type": "object",
            "properties": {"ok": {"type": "boolean"}},
            "required": ["ok"],
            "additionalProperties": False,
        },
        max_tokens=32,
    )
    content = LLMClient.extract_content(resp)
    print(f"Latency: {resp['_latency_s']:.2f}s")
    print("Content:", content)
    parsed = json.loads(content)
    assert parsed.get("ok") is True
    print("Smoke OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        _smoke()

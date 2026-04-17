"""End-to-end PICO extraction: abstract string -> PICOExtraction."""
from __future__ import annotations

import json
from typing import Optional

from pydantic import ValidationError

from .llm_client import LLMClient
from .prompts import FEW_SHOT_EXAMPLES, SYSTEM_PROMPT_V1, USER_TEMPLATE_V1
from .schema import PICO_JSON_SCHEMA, PICOExtraction


def build_messages(abstract: str, n_shots: int = 2) -> list[dict[str, str]]:
    msgs: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT_V1}]
    for ex in FEW_SHOT_EXAMPLES[:n_shots]:
        msgs.append({"role": "user", "content": USER_TEMPLATE_V1.format(abstract=ex["abstract"])})
        msgs.append({"role": "assistant", "content": json.dumps(ex["output"], ensure_ascii=False)})
    msgs.append({"role": "user", "content": USER_TEMPLATE_V1.format(abstract=abstract)})
    return msgs


def extract_pico(
    abstract: str,
    client: Optional[LLMClient] = None,
    n_shots: int = 2,
    use_schema: bool = True,
) -> tuple[Optional[PICOExtraction], dict]:
    """Return (extraction, debug). extraction is None if parsing failed."""
    client = client or LLMClient()
    messages = build_messages(abstract, n_shots=n_shots)

    resp = client.chat(
        messages=messages,
        json_schema=PICO_JSON_SCHEMA if use_schema else None,
    )
    raw = LLMClient.extract_content(resp)

    debug = {
        "raw": raw,
        "latency_s": resp.get("_latency_s"),
        "usage": resp.get("usage"),
        "valid_json": False,
        "valid_schema": False,
        "error": None,
    }

    try:
        parsed = json.loads(raw)
        debug["valid_json"] = True
    except json.JSONDecodeError as e:
        debug["error"] = f"json: {e}"
        return None, debug

    try:
        extraction = PICOExtraction.model_validate(parsed)
        debug["valid_schema"] = True
        return extraction, debug
    except ValidationError as e:
        debug["error"] = f"schema: {e}"
        return None, debug

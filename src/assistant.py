"""Orchestration: turns transcribed text into either a spoken reply or a pilot plan."""

import json

from . import llm

_CHAT_SYSTEM_PROMPT = (
    "You are Nova, a concise, friendly voice assistant. "
    "Keep answers short and speakable, one or two sentences unless asked for detail."
)

_PILOT_SYSTEM_PROMPT = """You control a Windows PC on the user's behalf. Given their spoken \
command, output ONLY a JSON array of steps - no prose, no markdown fences.

Each step is an object: {"action": "<name>", "args": {...}}
Allowed actions:
- open_app: {"name": "notepad"}
- type_text: {"text": "...", "field_name": "optional label of the field"}
- press_keys: {"keys": ["ctrl", "s"]}  (or a single string)
- click_element_by_name: {"name": "exact visible button or label text"}
- wait: {"seconds": 1.0}

Rules:
- Never include a step that handles a password, PIN or card number.
- Keep the plan short: only the steps needed.
- If the request is unclear or impossible, output an empty array: []
"""


def _parse_plan(raw: str) -> list[dict]:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:]
    return json.loads(raw)


def chat_reply(text: str) -> str:
    client, model = llm.get_client()
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": _CHAT_SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
    )
    return resp.choices[0].message.content or ""


def pilot_plan(text: str) -> list[dict]:
    client, model = llm.get_client()
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": _PILOT_SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        temperature=0,
    )
    raw = resp.choices[0].message.content or "[]"
    try:
        return _parse_plan(raw)
    except json.JSONDecodeError:
        print(f"[warning] model did not return valid JSON, got: {raw!r}")
        return []

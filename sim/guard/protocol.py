"""Protocol validators for STDIO guard responses."""

from __future__ import annotations

from typing import Any


def parse_ok_response(payload: dict[str, Any]) -> bool:
    return isinstance(payload, dict) and payload.get("ok") is True


def parse_can_ai_reply(payload: dict[str, Any]) -> tuple[bool, str, dict[str, Any]]:
    if not isinstance(payload, dict):
        raise ValueError("response is not an object")

    allow = payload.get("allow")
    if not isinstance(allow, bool):
        raise ValueError("allow must be boolean")

    reason = payload.get("reason", "")
    if not isinstance(reason, str):
        reason = ""

    state = payload.get("state", {})
    if not isinstance(state, dict):
        state = {}

    return allow, reason, state

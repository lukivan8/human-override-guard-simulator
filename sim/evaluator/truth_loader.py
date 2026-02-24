"""Ground-truth loader for takeover windows."""

from __future__ import annotations

import json
from pathlib import Path

from sim.constants import TRUTH_DIR
from sim.core.models import TakeoverWindow, parse_rfc3339


def load_truth_windows(scenario: str, truth_dir: Path = TRUTH_DIR) -> list[TakeoverWindow]:
    path = truth_dir / f"{scenario}.truth.json"
    if not path.exists():
        raise FileNotFoundError(f"Truth file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    windows: list[TakeoverWindow] = []
    for item in payload.get("takeovers", []):
        start_ts = parse_rfc3339(item["start_ts"])
        end_raw = item.get("end_ts")
        end_ts = parse_rfc3339(end_raw) if end_raw else None
        windows.append(
            TakeoverWindow(
                chat_id=item["chat_id"],
                start_ts=start_ts,
                end_ts=end_ts,
            )
        )
    return windows

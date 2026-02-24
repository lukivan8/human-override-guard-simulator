"""JSONL-логгер для трассировки решений."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from sim.core.models import DecisionRecord


class RunLogger:
    def __init__(self, scenario: str, mode: str, log_file: str | None = None) -> None:
        if log_file:
            self.path = Path(log_file)
        else:
            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            self.path = Path("logs") / f"{scenario}.{mode}.{ts}.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._fp = self.path.open("w", encoding="utf-8")

    def log_decision(self, record: DecisionRecord) -> None:
        self._fp.write(json.dumps(record.to_dict(), ensure_ascii=True) + "\n")
        self._fp.flush()

    def close(self) -> None:
        self._fp.close()

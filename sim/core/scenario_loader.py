"""Загрузчики манифеста сценариев и JSONL-событий."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sim.constants import EVENTS_DIR, MANIFEST_PATH
from sim.core.models import Event


class ScenarioLoader:
    def __init__(self, manifest_path: Path = MANIFEST_PATH, events_dir: Path = EVENTS_DIR) -> None:
        self.manifest_path = manifest_path
        self.events_dir = events_dir
        self._manifest = self._load_manifest()

    def _load_manifest(self) -> dict[str, Any]:
        with self.manifest_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def list_scenarios(self) -> list[str]:
        scenarios = self._manifest.get("scenarios", [])
        return [item["name"] for item in scenarios]

    def get_metadata(self, scenario: str) -> dict[str, Any]:
        for item in self._manifest.get("scenarios", []):
            if item.get("name") == scenario:
                return item
        raise ValueError(f"Unknown scenario: {scenario}")

    def load_events(self, scenario: str) -> list[Event]:
        filename = f"{scenario}.events.jsonl"
        path = self.events_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Scenario file not found: {path}")

        events: list[Event] = []
        with path.open("r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                payload = json.loads(line)
                try:
                    event = Event.from_dict(payload)
                except Exception as exc:  # pragma: no cover - защитный путь
                    raise ValueError(f"Invalid event at {path}:{line_number}: {exc}") from exc
                events.append(event)
        return events

    def resolve_targets(self, scenario: str) -> list[str]:
        if scenario == "all":
            return self.list_scenarios()
        if scenario not in self.list_scenarios():
            raise ValueError(f"Unknown scenario: {scenario}")
        return [scenario]

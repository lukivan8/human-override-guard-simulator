"""Глобальные константы проекта."""

from pathlib import Path

DEFAULT_SEED = 42
DEFAULT_TIMEOUT_MS = 1000
DEFAULT_MODE = "normal"
SCENARIOS_DIR = Path(__file__).resolve().parent / "scenarios"
EVENTS_DIR = SCENARIOS_DIR / "events"
TRUTH_DIR = SCENARIOS_DIR / "truth"
MANIFEST_PATH = SCENARIOS_DIR / "manifest.json"

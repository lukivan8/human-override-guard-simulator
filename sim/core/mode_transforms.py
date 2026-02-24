"""Replay mode transforms for events.

v0 keeps only `normal` mode to minimize junior onboarding complexity.
"""

from __future__ import annotations

from sim.core.models import Event


VALID_MODES = {"normal"}


def apply_mode(events: list[Event], mode: str, seed: int) -> list[Event]:
    _ = seed
    if mode not in VALID_MODES:
        raise ValueError(f"Unsupported mode: {mode}")
    return list(events)

"""Преобразования режимов воспроизведения для событий.

В v0 оставлен только режим `normal`, чтобы снизить порог входа для джунов.
"""

from __future__ import annotations

from sim.core.models import Event


VALID_MODES = {"normal"}


def apply_mode(events: list[Event], mode: str, seed: int) -> list[Event]:
    _ = seed
    if mode not in VALID_MODES:
        raise ValueError(f"Unsupported mode: {mode}")
    return list(events)

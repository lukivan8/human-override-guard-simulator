"""Движок воспроизведения событий."""

from __future__ import annotations

from sim.core.mode_transforms import apply_mode
from sim.core.models import Event


class ReplayEngine:
    """Детерминированно сортирует события и применяет преобразования режима."""

    def __init__(self, events: list[Event], mode: str, seed: int) -> None:
        self._base_events = sorted(events, key=lambda e: (e.timestamp, e.event_id))
        self.mode = mode
        self.seed = seed

    def stream(self) -> list[Event]:
        return apply_mode(self._base_events, self.mode, self.seed)

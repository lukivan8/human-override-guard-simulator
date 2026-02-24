"""Базовые контракты адаптера guard."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class GuardDecision:
    allow: bool
    reason: str
    state: dict[str, Any]
    guard_status: str


class GuardAdapter(ABC):
    @abstractmethod
    def reset(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def ingest(self, chat_id: str, event: dict[str, Any]) -> bool:
        raise NotImplementedError

    @abstractmethod
    def can_ai_reply(self, chat_id: str) -> GuardDecision:
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        raise NotImplementedError

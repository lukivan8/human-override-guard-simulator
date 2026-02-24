"""Shared data models for simulation and evaluation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


RFC3339_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def parse_rfc3339(value: str) -> datetime:
    """Parse RFC3339 timestamps used in scenarios and truth files."""
    if value.endswith("Z"):
        dt = datetime.strptime(value, RFC3339_FORMAT)
        return dt.replace(tzinfo=timezone.utc)
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def to_rfc3339(value: datetime) -> str:
    """Convert datetime to RFC3339 string in UTC."""
    return value.astimezone(timezone.utc).strftime(RFC3339_FORMAT)


@dataclass(frozen=True)
class Event:
    event_id: str
    chat_id: str
    timestamp: datetime
    event_type: str
    direction: str
    from_me: bool
    text: str
    source_hint: str
    transport_meta: dict[str, Any]
    auth_context: dict[str, Any]

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Event":
        required = [
            "event_id",
            "chat_id",
            "timestamp",
            "event_type",
            "direction",
            "from_me",
            "text",
            "source_hint",
            "transport_meta",
            "auth_context",
        ]
        missing = [key for key in required if key not in payload]
        if missing:
            raise ValueError(f"Missing event fields: {missing}")

        return cls(
            event_id=str(payload["event_id"]),
            chat_id=str(payload["chat_id"]),
            timestamp=parse_rfc3339(str(payload["timestamp"])),
            event_type=str(payload["event_type"]),
            direction=str(payload["direction"]),
            from_me=bool(payload["from_me"]),
            text=str(payload["text"]),
            source_hint=str(payload["source_hint"]),
            transport_meta=dict(payload.get("transport_meta", {})),
            auth_context=dict(payload.get("auth_context", {})),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "chat_id": self.chat_id,
            "timestamp": to_rfc3339(self.timestamp),
            "event_type": self.event_type,
            "direction": self.direction,
            "from_me": self.from_me,
            "text": self.text,
            "source_hint": self.source_hint,
            "transport_meta": self.transport_meta,
            "auth_context": self.auth_context,
        }


@dataclass(frozen=True)
class TakeoverWindow:
    chat_id: str
    start_ts: datetime
    end_ts: datetime | None

    def contains(self, ts: datetime) -> bool:
        if ts < self.start_ts:
            return False
        if self.end_ts is None:
            return True
        return ts <= self.end_ts


@dataclass
class DecisionRecord:
    scenario: str
    mode: str
    seed: int
    event_id: str
    chat_id: str
    event_ts: datetime
    allow: bool
    reason: str
    state_snapshot: dict[str, Any]
    latency_ms: float
    guard_status: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario": self.scenario,
            "mode": self.mode,
            "seed": self.seed,
            "event_id": self.event_id,
            "chat_id": self.chat_id,
            "event_ts": to_rfc3339(self.event_ts),
            "allow": self.allow,
            "blocked": not self.allow,
            "reason": self.reason,
            "state_snapshot": self.state_snapshot,
            "latency_ms": round(self.latency_ms, 3),
            "guard_status": self.guard_status,
        }

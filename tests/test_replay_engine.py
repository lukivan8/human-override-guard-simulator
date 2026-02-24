from sim.core.models import Event, parse_rfc3339
from sim.core.replay_engine import ReplayEngine


def _event(event_id: str, ts: str) -> Event:
    return Event(
        event_id=event_id,
        chat_id="chat-1",
        timestamp=parse_rfc3339(ts),
        event_type="message",
        direction="inbound",
        from_me=False,
        text="hello",
        source_hint="api",
        transport_meta={},
        auth_context={},
    )


def test_replay_sorts_by_timestamp_then_event_id() -> None:
    events = [
        _event("b", "2026-01-10T10:00:01Z"),
        _event("a", "2026-01-10T10:00:01Z"),
        _event("c", "2026-01-10T10:00:03Z"),
    ]

    out = ReplayEngine(events=events, mode="normal", seed=42).stream()
    assert [e.event_id for e in out] == ["a", "b", "c"]

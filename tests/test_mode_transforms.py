from sim.core.mode_transforms import apply_mode
from sim.core.models import Event, parse_rfc3339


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


def test_normal_mode_is_stable_copy() -> None:
    events = [_event("e2", "2026-01-10T10:00:02Z"), _event("e1", "2026-01-10T10:00:01Z")]
    out = apply_mode(events, mode="normal", seed=42)

    assert out == events
    assert out is not events

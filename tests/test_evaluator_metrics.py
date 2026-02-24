from sim.core.models import DecisionRecord, TakeoverWindow, parse_rfc3339
from sim.evaluator.metrics import compute_scenario_metrics


def _decision(event_id: str, ts: str, allow: bool) -> DecisionRecord:
    return DecisionRecord(
        scenario="s",
        mode="normal",
        seed=42,
        event_id=event_id,
        chat_id="chat-1",
        event_ts=parse_rfc3339(ts),
        allow=allow,
        reason="r",
        state_snapshot={"x": 1},
        latency_ms=1.0,
        guard_status="ok",
    )


def test_metrics_basic_counts() -> None:
    windows = [TakeoverWindow(chat_id="chat-1", start_ts=parse_rfc3339("2026-01-10T10:00:05Z"), end_ts=None)]
    decisions = [
        _decision("e1", "2026-01-10T10:00:01Z", True),   # Истинно отрицательный
        _decision("e2", "2026-01-10T10:00:06Z", False),  # Истинно положительный
        _decision("e3", "2026-01-10T10:00:07Z", True),   # Ложно отрицательный
        _decision("e4", "2026-01-10T10:00:02Z", False),  # Ложно положительный
    ]

    m = compute_scenario_metrics("s", decisions, windows)
    assert (m.tp, m.fp, m.tn, m.fn) == (1, 1, 1, 1)
    assert m.precision == 0.5
    assert m.recall == 0.5
    assert m.false_positive_rate == 0.5

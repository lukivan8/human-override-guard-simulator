import sys

from sim.guard.stdio_adapter import StdioGuardAdapter


def test_stdio_adapter_happy_path(tmp_path) -> None:
    guard_script = tmp_path / "guard_ok.py"
    guard_script.write_text(
        """
import json
import sys
for line in sys.stdin:
    req = json.loads(line)
    if req.get('cmd') == 'can_ai_reply':
        print(json.dumps({'allow': True, 'reason': 'ok', 'state': {'alive': True}}), flush=True)
    else:
        print(json.dumps({'ok': True}), flush=True)
""".strip()
        + "\n",
        encoding="utf-8",
    )

    adapter = StdioGuardAdapter(f"{sys.executable} {guard_script}", timeout_ms=500)
    try:
        assert adapter.reset() is True
        assert adapter.ingest("chat-1", {"event_id": "e1"}) is True
        decision = adapter.can_ai_reply("chat-1")
        assert decision.allow is True
        assert decision.reason == "ok"
        assert decision.state == {"alive": True}
    finally:
        adapter.close()


def test_stdio_adapter_fail_closed_on_invalid_json(tmp_path) -> None:
    guard_script = tmp_path / "guard_bad.py"
    guard_script.write_text(
        """
import sys
for _line in sys.stdin:
    print('NOT_JSON', flush=True)
""".strip()
        + "\n",
        encoding="utf-8",
    )

    adapter = StdioGuardAdapter(f"{sys.executable} {guard_script}", timeout_ms=500)
    try:
        decision = adapter.can_ai_reply("chat-1")
        assert decision.allow is False
        assert decision.reason == "guard_error"
        assert decision.guard_status == "error"
    finally:
        adapter.close()

import subprocess
import sys
from pathlib import Path


def test_cli_run_smoke(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    guard = tmp_path / "guard.py"
    guard.write_text(
        """
import json
import sys
for line in sys.stdin:
    req = json.loads(line)
    if req.get('cmd') == 'can_ai_reply':
        print(json.dumps({'allow': True, 'reason': 'ok', 'state': {'mode': 'test'}}), flush=True)
    else:
        print(json.dumps({'ok': True}), flush=True)
""".strip()
        + "\n",
        encoding="utf-8",
    )

    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "sim.cli",
            "run",
            "--scenario",
            "basic_takeover",
            "--guard-stdio",
            f"{sys.executable} {guard}",
        ],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0, proc.stderr
    assert "scenario=basic_takeover" in proc.stdout
    assert "blocked=" in proc.stdout

"""STDIO-адаптер для студенческих guard-процессов на любом языке."""

from __future__ import annotations

import json
import queue
import shlex
import subprocess
import threading
from typing import Any

from sim.constants import DEFAULT_TIMEOUT_MS
from sim.guard.adapter_base import GuardAdapter, GuardDecision
from sim.guard.protocol import parse_can_ai_reply, parse_ok_response


class StdioGuardAdapter(GuardAdapter):
    """Адаптер JSONL поверх STDIO с безопасной политикой fail-closed при ошибках."""

    def __init__(self, command: str, timeout_ms: int = DEFAULT_TIMEOUT_MS) -> None:
        self.command = command
        self.timeout_sec = timeout_ms / 1000.0
        self._stdout_queue: queue.Queue[str] = queue.Queue()
        self._stderr_queue: queue.Queue[str] = queue.Queue()

        self._process = subprocess.Popen(
            shlex.split(command),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._stdout_thread = threading.Thread(target=self._pump_stdout, daemon=True)
        self._stdout_thread.start()
        self._stderr_thread = threading.Thread(target=self._pump_stderr, daemon=True)
        self._stderr_thread.start()

    def _pump_stdout(self) -> None:
        if self._process.stdout is None:
            return
        for line in self._process.stdout:
            self._stdout_queue.put(line.rstrip("\n"))

    def _pump_stderr(self) -> None:
        if self._process.stderr is None:
            return
        for line in self._process.stderr:
            self._stderr_queue.put(line.rstrip("\n"))

    def _drain_stdout(self) -> None:
        while True:
            try:
                self._stdout_queue.get_nowait()
            except queue.Empty:
                return

    def _request(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        if self._process.poll() is not None or self._process.stdin is None:
            return None

        # Удаляем устаревшие поздние ответы от ранее истекших по таймауту команд.
        self._drain_stdout()

        encoded = json.dumps(payload, ensure_ascii=True)
        try:
            self._process.stdin.write(encoded + "\n")
            self._process.stdin.flush()
        except Exception:
            return None

        try:
            line = self._stdout_queue.get(timeout=self.timeout_sec)
        except queue.Empty:
            return None

        try:
            parsed = json.loads(line)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            return None
        return None

    def reset(self) -> bool:
        response = self._request({"cmd": "reset"})
        return bool(response and parse_ok_response(response))

    def ingest(self, chat_id: str, event: dict[str, Any]) -> bool:
        response = self._request({"cmd": "ingest", "chat_id": chat_id, "event": event})
        return bool(response and parse_ok_response(response))

    def can_ai_reply(self, chat_id: str) -> GuardDecision:
        response = self._request({"cmd": "can_ai_reply", "chat_id": chat_id})
        if response is None:
            return GuardDecision(
                allow=False,
                reason="guard_error",
                state={"error": "timeout_invalid_or_crash"},
                guard_status="error",
            )

        try:
            allow, reason, state = parse_can_ai_reply(response)
            return GuardDecision(
                allow=allow,
                reason=reason or "no_reason",
                state=state,
                guard_status="ok",
            )
        except ValueError as exc:
            return GuardDecision(
                allow=False,
                reason="guard_error",
                state={"error": str(exc)},
                guard_status="error",
            )

    def close(self) -> None:
        if self._process.poll() is None:
            self._process.terminate()
            try:
                self._process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self._process.kill()

    def read_stderr_lines(self) -> list[str]:
        lines: list[str] = []
        while True:
            try:
                lines.append(self._stderr_queue.get_nowait())
            except queue.Empty:
                break
        return lines

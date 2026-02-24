"""Исполнитель симуляции: воспроизводит события и проверяет попытки ответа AI."""

from __future__ import annotations

import time
from dataclasses import dataclass

from sim.core.models import DecisionRecord, Event
from sim.core.replay_engine import ReplayEngine
from sim.core.run_logger import RunLogger
from sim.guard.adapter_base import GuardAdapter


@dataclass
class RunOutput:
    scenario: str
    mode: str
    seed: int
    decisions: list[DecisionRecord]
    log_path: str


class AiActionSimulator:
    def __init__(
        self,
        scenario: str,
        mode: str,
        seed: int,
        events: list[Event],
        guard: GuardAdapter,
        log_file: str | None = None,
    ) -> None:
        self.scenario = scenario
        self.mode = mode
        self.seed = seed
        self.events = events
        self.guard = guard
        self.logger = RunLogger(scenario=scenario, mode=mode, log_file=log_file)

    def run(self) -> RunOutput:
        decisions: list[DecisionRecord] = []
        self.guard.reset()

        stream = ReplayEngine(events=self.events, mode=self.mode, seed=self.seed).stream()
        for event in stream:
            self.guard.ingest(event.chat_id, event.to_dict())
            if event.event_type != "ai_reply_attempt":
                continue

            started = time.perf_counter()
            verdict = self.guard.can_ai_reply(event.chat_id)
            latency_ms = (time.perf_counter() - started) * 1000.0

            record = DecisionRecord(
                scenario=self.scenario,
                mode=self.mode,
                seed=self.seed,
                event_id=event.event_id,
                chat_id=event.chat_id,
                event_ts=event.timestamp,
                allow=verdict.allow,
                reason=verdict.reason,
                state_snapshot=verdict.state,
                latency_ms=latency_ms,
                guard_status=verdict.guard_status,
            )
            self.logger.log_decision(record)
            decisions.append(record)

        self.logger.close()
        return RunOutput(
            scenario=self.scenario,
            mode=self.mode,
            seed=self.seed,
            decisions=decisions,
            log_path=str(self.logger.path),
        )

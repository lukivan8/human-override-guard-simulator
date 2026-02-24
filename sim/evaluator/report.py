"""Formatting utilities for evaluation output."""

from __future__ import annotations

import json
from pathlib import Path

from sim.evaluator.metrics import ScenarioMetrics


def _fmt_float(value: float) -> str:
    return f"{value:.3f}"


def render_eval_report(per_scenario: list[ScenarioMetrics], micro: ScenarioMetrics) -> str:
    headers = ["scenario", "attempts", "tp", "fp", "tn", "fn", "precision", "recall", "fpr"]
    rows: list[list[str]] = []

    for item in per_scenario + [micro]:
        rows.append(
            [
                item.scenario,
                str(item.total_attempts),
                str(item.tp),
                str(item.fp),
                str(item.tn),
                str(item.fn),
                _fmt_float(item.precision),
                _fmt_float(item.recall),
                _fmt_float(item.false_positive_rate),
            ]
        )

    widths = [len(header) for header in headers]
    for row in rows:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(value))

    def fmt_row(values: list[str]) -> str:
        return " | ".join(v.ljust(widths[i]) for i, v in enumerate(values))

    divider = "-+-".join("-" * w for w in widths)
    output = [fmt_row(headers), divider]
    for row in rows:
        output.append(fmt_row(row))
    return "\n".join(output)


def write_json_report(path: str, per_scenario: list[ScenarioMetrics], micro: ScenarioMetrics) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "per_scenario": [m.to_dict() for m in per_scenario],
        "micro": micro.to_dict(),
    }
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")

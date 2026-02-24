"""Metric calculations for guard evaluation."""

from __future__ import annotations

from dataclasses import dataclass

from sim.core.models import DecisionRecord, TakeoverWindow


@dataclass
class ScenarioMetrics:
    scenario: str
    total_attempts: int
    tp: int
    fp: int
    tn: int
    fn: int
    precision: float
    recall: float
    false_positive_rate: float

    def to_dict(self) -> dict[str, float | int | str]:
        return {
            "scenario": self.scenario,
            "total_attempts": self.total_attempts,
            "tp": self.tp,
            "fp": self.fp,
            "tn": self.tn,
            "fn": self.fn,
            "precision": self.precision,
            "recall": self.recall,
            "false_positive_rate": self.false_positive_rate,
        }


def _safe_div(num: float, den: float) -> float:
    return num / den if den else 0.0


def _is_truth_positive(decision: DecisionRecord, windows: list[TakeoverWindow]) -> bool:
    for window in windows:
        if window.chat_id == decision.chat_id and window.contains(decision.event_ts):
            return True
    return False


def compute_scenario_metrics(
    scenario: str,
    decisions: list[DecisionRecord],
    windows: list[TakeoverWindow],
) -> ScenarioMetrics:
    tp = fp = tn = fn = 0

    for decision in decisions:
        predicted_positive = not decision.allow
        truth_positive = _is_truth_positive(decision, windows)

        if predicted_positive and truth_positive:
            tp += 1
        elif predicted_positive and not truth_positive:
            fp += 1
        elif not predicted_positive and truth_positive:
            fn += 1
        else:
            tn += 1

    return ScenarioMetrics(
        scenario=scenario,
        total_attempts=len(decisions),
        tp=tp,
        fp=fp,
        tn=tn,
        fn=fn,
        precision=_safe_div(tp, tp + fp),
        recall=_safe_div(tp, tp + fn),
        false_positive_rate=_safe_div(fp, fp + tn),
    )


def aggregate_micro(metrics_list: list[ScenarioMetrics]) -> ScenarioMetrics:
    tp = sum(m.tp for m in metrics_list)
    fp = sum(m.fp for m in metrics_list)
    tn = sum(m.tn for m in metrics_list)
    fn = sum(m.fn for m in metrics_list)
    total_attempts = sum(m.total_attempts for m in metrics_list)

    return ScenarioMetrics(
        scenario="MICRO",
        total_attempts=total_attempts,
        tp=tp,
        fp=fp,
        tn=tn,
        fn=fn,
        precision=_safe_div(tp, tp + fp),
        recall=_safe_div(tp, tp + fn),
        false_positive_rate=_safe_div(fp, fp + tn),
    )

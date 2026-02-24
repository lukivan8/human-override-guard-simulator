"""Точка входа CLI для симулятора Human Override Guard."""

from __future__ import annotations

import argparse
from typing import Sequence

from sim.constants import DEFAULT_MODE, DEFAULT_SEED, DEFAULT_TIMEOUT_MS
from sim.core.ai_action_simulator import AiActionSimulator, RunOutput
from sim.core.mode_transforms import VALID_MODES
from sim.core.scenario_loader import ScenarioLoader
from sim.evaluator.metrics import aggregate_micro, compute_scenario_metrics
from sim.evaluator.report import render_eval_report, write_json_report
from sim.evaluator.truth_loader import load_truth_windows
from sim.guard.stdio_adapter import StdioGuardAdapter


def _run_single_scenario(
    scenario: str,
    guard_command: str,
    mode: str,
    seed: int,
    timeout_ms: int,
    log_file: str | None = None,
) -> RunOutput:
    loader = ScenarioLoader()
    events = loader.load_events(scenario)
    adapter = StdioGuardAdapter(command=guard_command, timeout_ms=timeout_ms)
    try:
        simulator = AiActionSimulator(
            scenario=scenario,
            mode=mode,
            seed=seed,
            events=events,
            guard=adapter,
            log_file=log_file,
        )
        return simulator.run()
    finally:
        adapter.close()


def cmd_run(args: argparse.Namespace) -> int:
    run_output = _run_single_scenario(
        scenario=args.scenario,
        guard_command=args.guard_stdio,
        mode=args.mode,
        seed=args.seed,
        timeout_ms=args.timeout_ms,
        log_file=args.log_file,
    )

    total = len(run_output.decisions)
    blocked = sum(1 for d in run_output.decisions if not d.allow)
    allowed = total - blocked

    print(f"scenario={run_output.scenario}")
    print(f"decisions_total={total}")
    print(f"allowed={allowed}")
    print(f"blocked={blocked}")
    print(f"log_file={run_output.log_path}")
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    loader = ScenarioLoader()
    scenarios = loader.resolve_targets(args.scenario)

    metrics = []
    for scenario in scenarios:
        run_output = _run_single_scenario(
            scenario=scenario,
            guard_command=args.guard_stdio,
            mode=args.mode,
            seed=args.seed,
            timeout_ms=args.timeout_ms,
            log_file=None,
        )
        windows = load_truth_windows(scenario)
        metric = compute_scenario_metrics(
            scenario=scenario,
            decisions=run_output.decisions,
            windows=windows,
        )
        metrics.append(metric)

    micro = aggregate_micro(metrics)
    report = render_eval_report(metrics, micro)
    print(report)

    if args.report_json:
        write_json_report(args.report_json, metrics, micro)
        print(f"json_report={args.report_json}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sim", description="Human Override Guard simulator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run one scenario")
    run_parser.add_argument("--scenario", required=True, help="Scenario name")
    run_parser.add_argument("--guard-stdio", required=True, help="Guard process command")
    run_parser.add_argument("--mode", default=DEFAULT_MODE, choices=sorted(VALID_MODES))
    run_parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    run_parser.add_argument("--timeout-ms", type=int, default=DEFAULT_TIMEOUT_MS)
    run_parser.add_argument("--log-file", default=None)
    run_parser.set_defaults(func=cmd_run)

    eval_parser = subparsers.add_parser("eval", help="Evaluate one or all scenarios")
    eval_parser.add_argument("--scenario", required=True, help="Scenario name or 'all'")
    eval_parser.add_argument("--guard-stdio", required=True, help="Guard process command")
    eval_parser.add_argument("--mode", default=DEFAULT_MODE, choices=sorted(VALID_MODES))
    eval_parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    eval_parser.add_argument("--timeout-ms", type=int, default=DEFAULT_TIMEOUT_MS)
    eval_parser.add_argument("--report-json", default=None)
    eval_parser.set_defaults(func=cmd_eval)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

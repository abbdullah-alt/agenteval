"""Command-line interface for AgentEval (`agenteval run | list | compare | serve`)."""

from __future__ import annotations

import argparse
import sys

import uvicorn

from agenteval.runner import EvalRunner, load_dataset
from agenteval.server import DEFAULT_MODELS, create_app
from agenteval.storage import TraceStore


def _print_summary_table(run) -> None:
    print(f"\nBenchmark: {run.name}  (run_id={run.id})")
    print(f"Dataset:   {run.dataset_name}")
    print("-" * 92)
    print(
        f"{'Model':<24} {'Pass':<9} {'Score':<8} {'SemSim':<8} {'ToolF1':<8} {'AvgLat':<10} {'Cost USD':<10}"
    )
    print("-" * 92)
    for s in run.summaries:
        print(
            f"{s.model:<24} "
            f"{s.tasks_passed}/{s.tasks_total:<6} "
            f"{s.avg_score:<8.2f} "
            f"{s.avg_semantic_score:<8.2f} "
            f"{s.avg_tool_f1:<8.2f} "
            f"{s.avg_latency_ms:<8.0f}ms "
            f"${s.total_cost_usd:<9.5f}"
        )
    print("-" * 92)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agenteval",
        description="Open-source evaluation framework and trace dashboard for LLM agents.",
    )
    parser.add_argument(
        "--db",
        default=".agenteval/traces.db",
        help="Path to SQLite trace store (default: .agenteval/traces.db)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run a YAML/JSON benchmark dataset across models")
    run_p.add_argument("dataset", help="Path to tasks.yaml dataset file")
    run_p.add_argument(
        "--models",
        nargs="+",
        default=DEFAULT_MODELS,
        help="Models to evaluate side-by-side",
    )
    run_p.add_argument("--name", default=None, help="Custom benchmark run name")

    sub.add_parser("list", help="List recent benchmark runs")

    cmp_p = sub.add_parser("compare", help="Print model summary table for a run ID")
    cmp_p.add_argument("run_id", help="Benchmark run ID")

    srv_p = sub.add_parser("serve", help="Start the FastAPI + React trace dashboard")
    srv_p.add_argument("--host", default="127.0.0.1")
    srv_p.add_argument("--port", type=int, default=8000)

    args = parser.parse_args(argv)
    store = TraceStore(args.db)

    if args.command == "run":
        dataset = load_dataset(args.dataset)
        runner = EvalRunner(store=store)
        result = runner.run(dataset, args.models, run_name=args.name)
        _print_summary_table(result)
        return 0

    if args.command == "list":
        runs = store.list_runs()
        if not runs:
            print("No benchmark runs recorded yet. Run `agenteval run examples/tasks.yaml`.")
            return 0
        for r in runs:
            print(f"{r.id}  |  {r.created_at[:19]}  |  {r.name}  ({len(r.models)} models)")
        return 0

    if args.command == "compare":
        run = store.get_run(args.run_id)
        if run is None:
            print(f"Run not found: {args.run_id}", file=sys.stderr)
            return 1
        _print_summary_table(run)
        return 0

    if args.command == "serve":
        app = create_app(args.db)
        uvicorn.run(app, host=args.host, port=args.port)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Markdown and CSV benchmark report exporters for AgentEval."""

from __future__ import annotations

import csv
import io

from agenteval.models import BenchmarkRun


def export_run_markdown(run: BenchmarkRun) -> str:
    """Format a BenchmarkRun as a clean GitHub-Flavored Markdown leaderboard."""
    lines: list[str] = [
        f"# AgentEval Benchmark Report — {run.name}",
        "",
        f"- **Run ID:** `{run.id}`",
        f"- **Dataset:** `{run.dataset_name}`",
        f"- **Models:** {', '.join(run.models)}",
        f"- **Created At:** {run.created_at}",
        "",
        "## Model Leaderboard",
        "",
        "| Model | Pass Rate | Avg Score | Semantic Sim | Tool F1 | Avg Latency | Total Cost |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for s in run.summaries:
        lines.append(
            f"| `{s.model}` | {s.tasks_passed}/{s.tasks_total} ({s.pass_rate * 100:.0f}%) "
            f"| {s.avg_score * 100:.1f}% | {s.avg_semantic_score * 100:.1f}% "
            f"| {s.avg_tool_f1 * 100:.1f}% | {s.avg_latency_ms:.0f} ms | ${s.total_cost_usd:.5f} |"
        )

    return "\n".join(lines)


def export_run_csv(run: BenchmarkRun) -> str:
    """Export all individual traces in a BenchmarkRun as CSV."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "run_id",
            "task_id",
            "task_name",
            "model",
            "passed",
            "overall_score",
            "latency_ms",
            "prompt_tokens",
            "completion_tokens",
            "cost_usd",
        ]
    )
    for t in run.traces:
        writer.writerow(
            [
                t.run_id,
                t.task_id,
                t.task_name,
                t.model,
                t.passed,
                t.overall_score,
                t.latency_ms,
                t.prompt_tokens,
                t.completion_tokens,
                t.cost_usd,
            ]
        )
    return buf.getvalue()

"""Unit tests for Markdown and CSV benchmark report exporters."""

from pathlib import Path

from agenteval.exporters import export_run_csv, export_run_markdown
from agenteval.runner import EvalRunner, load_dataset


def test_export_markdown_and_csv() -> None:
    ds_path = Path(__file__).resolve().parents[1] / "examples" / "tasks.yaml"
    dataset = load_dataset(ds_path)
    run = EvalRunner().run(dataset, ["gpt-4o-mini", "llama-3.1-8b-local"], run_name="Export Test")

    md = export_run_markdown(run)
    assert "# AgentEval Benchmark Report — Export Test" in md
    assert "`gpt-4o-mini`" in md
    assert "`llama-3.1-8b-local`" in md

    csv_text = export_run_csv(run)
    lines = [line for line in csv_text.strip().splitlines() if line]
    assert lines[0].startswith("run_id,task_id,task_name,model")
    assert len(lines) == 1 + len(run.traces)

"""Unit tests for local SQLite TraceStore persistence."""

import json
from pathlib import Path

from agenteval.models import BenchmarkRun
from agenteval.storage import TraceStore


def test_trace_store_crud_and_export(tmp_path: Path) -> None:
    store = TraceStore(tmp_path / "store.db")
    assert store.list_runs() == []

    run = BenchmarkRun(
        name="Storage Test",
        dataset_name="mini-ds",
        models=["gpt-4o-mini"],
    )
    store.save_run(run)

    fetched = store.get_run(run.id)
    assert fetched is not None
    assert fetched.name == "Storage Test"

    exported = store.export_run_json(run.id)
    assert exported is not None
    assert json.loads(exported)["id"] == run.id

    assert store.delete_run(run.id) is True
    assert store.delete_run(run.id) is False
    assert store.get_run(run.id) is None

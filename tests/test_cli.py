"""Unit tests for the agenteval CLI (`run`, `list`, `compare`)."""

from pathlib import Path

from agenteval.cli import main


def test_cli_run_list_and_compare(tmp_path: Path, capsys) -> None:
    db_file = tmp_path / "cli_test.db"
    ds_path = Path(__file__).resolve().parents[1] / "examples" / "tasks.yaml"

    exit_code = main(
        [
            "--db",
            str(db_file),
            "run",
            str(ds_path),
            "--models",
            "gpt-4o-mini",
            "llama-3.1-8b-local",
            "--name",
            "CLI Smoke Run",
        ]
    )
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "CLI Smoke Run" in out
    assert "gpt-4o-mini" in out

    assert main(["--db", str(db_file), "list"]) == 0
    list_out = capsys.readouterr().out
    run_id = list_out.strip().splitlines()[0].split("|")[0].strip()

    assert main(["--db", str(db_file), "compare", run_id]) == 0
    assert "CLI Smoke Run" in capsys.readouterr().out
    assert main(["--db", str(db_file), "compare", "non-existent-id"]) == 1

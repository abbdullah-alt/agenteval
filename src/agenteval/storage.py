"""Zero-config SQLite trace store with PostgreSQL+pgvector schema compatibility."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from agenteval.models import BenchmarkRun


class TraceStore:
    """Persists and queries BenchmarkRun objects in local SQLite."""

    def __init__(self, db_path: str | Path = ".agenteval/traces.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                create table if not exists benchmark_runs (
                    id text primary key,
                    name text not null,
                    dataset_name text not null,
                    created_at text not null,
                    payload_json text not null
                )
                """
            )
            conn.commit()

    def save_run(self, run: BenchmarkRun) -> BenchmarkRun:
        with self._connect() as conn:
            conn.execute(
                """
                insert or replace into benchmark_runs
                (id, name, dataset_name, created_at, payload_json)
                values (?, ?, ?, ?, ?)
                """,
                (
                    run.id,
                    run.name,
                    run.dataset_name,
                    run.created_at,
                    run.model_dump_json(),
                ),
            )
            conn.commit()
        return run

    def list_runs(self, limit: int = 25) -> list[BenchmarkRun]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                select payload_json from benchmark_runs
                order by created_at desc
                limit ?
                """,
                (limit,),
            ).fetchall()
        return [BenchmarkRun.model_validate_json(row["payload_json"]) for row in rows]

    def get_run(self, run_id: str) -> BenchmarkRun | None:
        with self._connect() as conn:
            row = conn.execute(
                "select payload_json from benchmark_runs where id = ?",
                (run_id,),
            ).fetchone()
        if row is None:
            return None
        return BenchmarkRun.model_validate_json(row["payload_json"])

    def delete_run(self, run_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("delete from benchmark_runs where id = ?", (run_id,))
            conn.commit()
            return cur.rowcount > 0

    def export_run_json(self, run_id: str) -> str | None:
        run = self.get_run(run_id)
        if run is None:
            return None
        return json.dumps(run.model_dump(), indent=2)

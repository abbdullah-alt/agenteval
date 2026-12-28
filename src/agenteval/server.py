"""FastAPI REST API and static dashboard server for AgentEval."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agenteval.models import BenchmarkRun
from agenteval.runner import EvalRunner, load_dataset
from agenteval.storage import TraceStore

DEFAULT_MODELS = ["claude-3-5-sonnet", "gpt-4o-mini", "llama-3.1-8b-local"]


class RunBenchmarkRequest(BaseModel):
    run_name: str = Field(default="Multi-Model Agent Benchmark")
    models: list[str] = Field(default_factory=lambda: list(DEFAULT_MODELS))


def _default_dataset_path() -> Path:
    candidates = [
        Path.cwd() / "examples" / "tasks.yaml",
        Path(__file__).resolve().parents[2] / "examples" / "tasks.yaml",
    ]
    for cand in candidates:
        if cand.exists():
            return cand
    return candidates[0]


def create_app(db_path: str | Path | None = None) -> FastAPI:
    app = FastAPI(
        title="AgentEval API",
        version="1.0.0",
        description="Open-source LLM agent evaluation and side-by-side trace comparison API.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    store = TraceStore(db_path or os.environ.get("AGENTEVAL_DB", ".agenteval/traces.db"))

    # Seed one real multi-model benchmark on first startup so the dashboard is immediately live
    if not store.list_runs(limit=1):
        ds_path = _default_dataset_path()
        if ds_path.exists():
            dataset = load_dataset(ds_path)
            EvalRunner(store=store).run(
                dataset,
                DEFAULT_MODELS,
                run_name="Baseline: E-Commerce RAG Agent Suite",
            )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "agenteval", "version": "1.0.0"}

    @app.get("/api/runs", response_model=list[BenchmarkRun])
    def list_runs() -> list[BenchmarkRun]:
        return store.list_runs(limit=25)

    @app.get("/api/runs/{run_id}", response_model=BenchmarkRun)
    def get_run(run_id: str) -> BenchmarkRun:
        run = store.get_run(run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Benchmark run not found")
        return run

    @app.delete("/api/runs/{run_id}")
    def delete_run(run_id: str) -> dict[str, bool]:
        if not store.delete_run(run_id):
            raise HTTPException(status_code=404, detail="Benchmark run not found")
        return {"deleted": True}

    @app.post("/api/runs/demo", response_model=BenchmarkRun)
    def trigger_demo_run(req: RunBenchmarkRequest) -> BenchmarkRun:
        ds_path = _default_dataset_path()
        if not ds_path.exists():
            raise HTTPException(status_code=404, detail="examples/tasks.yaml not found")
        dataset = load_dataset(ds_path)
        models = req.models or list(DEFAULT_MODELS)
        return EvalRunner(store=store).run(dataset, models, run_name=req.run_name)

    # Serve built React dashboard if dashboard/dist exists
    dist_dir = Path(__file__).resolve().parents[2] / "dashboard" / "dist"
    if dist_dir.exists():
        assets_dir = dist_dir / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

        @app.get("/{full_path:path}")
        def serve_spa(full_path: str) -> FileResponse:
            target = dist_dir / full_path
            if full_path and target.is_file():
                return FileResponse(target)
            return FileResponse(dist_dir / "index.html")

    return app


app = create_app()

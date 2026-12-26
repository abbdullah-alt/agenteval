# Implementation Plan: AgentEval v1.0

## Package & Directory Layout
- `pyproject.toml` — PyPI metadata, dependencies (`pydantic`, `fastapi`, `uvicorn`, `pyyaml`, `httpx`), optional `[postgres]` (`psycopg[binary]`, `pgvector`) and `[dev]` (`pytest`).
- `src/agenteval/`
  - `models.py` — Pydantic v2 schemas for tasks, datasets, trace steps, traces, scores, and runs.
  - `pricing.py` — Model token pricing table and USD cost calculator.
  - `tracer.py` — `TraceContext` and `@trace_agent` decorator for framework-agnostic step tracing.
  - `evaluators.py` — Exact/substring match, Tool Trajectory F1, Semantic Cosine Similarity (384-dim deterministic embedding + cosine), Latency & Cost budget evaluators.
  - `storage.py` — SQLite local store (with seeded multi-model demo benchmark) + PostgreSQL/`pgvector` configuration hook.
  - `runner.py` — YAML dataset loader and multi-model `EvalRunner` + built-in deterministic simulated multi-model agent harness for zero-key benchmarking.
  - `adapters.py` — Drop-in adapters for LangChain, LlamaIndex, and `LocalRAG`.
  - `server.py` — FastAPI backend serving REST API + built React dashboard static bundle.
  - `cli.py` — `agenteval` CLI (`run`, `list`, `compare`, `serve`).
- `db/schema.sql` — PostgreSQL + `pgvector` schema (`eval_runs`, `agent_traces`, `trace_steps`, `trace_embeddings` with HNSW index).
- `dashboard/` — React 19 + Vite + TypeScript + Tailwind CSS v4 side-by-side trace comparison UI.
- `examples/tasks.yaml` — Sample multi-step agent evaluation dataset.
- `tests/` — `pytest` suite for SDK, evaluators, storage, adapters, and FastAPI routes.
- `Dockerfile`, `docker-compose.yml`, `.github/workflows/ci.yml`, `README.md`.

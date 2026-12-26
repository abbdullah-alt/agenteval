# AgentEval Engineering Constitution

## 1. Mission
AgentEval is an open-source, framework-agnostic Python SDK, CLI, and side-by-side trace comparison dashboard for evaluating LLM agents across multiple models on accuracy, tool trajectory, semantic similarity, latency, and token cost.

## 2. Non-Negotiable Principles
- **Publishable Python Packaging:** Standard `src/` layout with `pyproject.toml`, typed Pydantic v2 models, console entrypoint `agenteval`, and zero mandatory external API keys to run local benchmarks and tests.
- **Deterministic & Reproducible Evals:** Every evaluator (exact/substring, tool trajectory F1, semantic cosine similarity, latency/cost budgets) MUST be deterministic and covered by `pytest`.
- **PostgreSQL + pgvector First, Zero-Config Local Fallback:** Ship a production `pgvector` SQL schema (`db/schema.sql`) and Docker Compose stack while defaulting to zero-config local SQLite (`.agenteval/traces.db`) so developers can run `agenteval serve` in one command.
- **Framework-Agnostic Integrations:** Provide clean, lightweight adapters for LangChain, LlamaIndex, and `LocalRAG` without hard-requiring heavy optional dependencies at import time.
- **Side-by-Side Observability UI:** React + TypeScript + Tailwind dashboard built for fast side-by-side trace inspection with zero console errors.
- **Verification Gate:** `pytest` and `dashboard` production build (`npm run build`) MUST pass before queueing commits.

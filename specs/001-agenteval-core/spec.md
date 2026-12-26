# Feature Specification: AgentEval v1.0

## Problem Statement
Teams building LLM agents struggle to compare models (e.g., GPT-4o-mini vs Claude 3.5 Sonnet vs local Llama 3.1) objectively across multi-step tool calls, cost, latency, and semantic accuracy. Existing platforms are either closed-source SaaS or tightly coupled to a single agent framework.

## User Stories
1. **Define & Run Benchmarks (Developer):** Define agent tasks in YAML (`examples/tasks.yaml`) or Python, run them across multiple models via `agenteval run`, and get a terminal summary table of pass rate, semantic score, tool F1, latency, and cost.
2. **Trace Any Agent (Developer):** Wrap any Python function, LangChain chain, LlamaIndex engine, or `LocalRAG` client with `@trace_agent` or `TraceContext` to capture structured tool/LLM/retrieval steps.
3. **Compare Traces Side-by-Side (Engineer):** Launch `agenteval serve` to open the React dashboard, compare model scorecards, trigger live benchmark runs, and inspect Model A vs Model B execution traces side-by-side per task.
4. **Scale to PostgreSQL + pgvector (Team):** Deploy with `docker compose up` backed by `pgvector/pgvector:pg16` for semantic vector indexing and persistent team trace storage.

## Acceptance Criteria
- [ ] `agenteval` Python package installs cleanly (`pip install -e .`) and exposes the `agenteval` CLI.
- [ ] Evaluators (Exact, Tool Trajectory F1, Semantic Similarity, Latency/Cost budgets) pass deterministic `pytest` tests.
- [ ] FastAPI endpoints (`/api/health`, `/api/runs`, `/api/runs/{id}`, `/api/runs/demo`) pass `pytest` `TestClient` tests.
- [ ] React side-by-side dashboard builds cleanly (`npm run build`) and renders with 0 console errors in Playwright.

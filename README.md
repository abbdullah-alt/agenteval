# AgentEval — Open-Source Eval Framework for LLM Agents

[![CI](https://github.com/abbdullah-alt/agenteval/actions/workflows/ci.yml/badge.svg)](https://github.com/abbdullah-alt/agenteval/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![pgvector](https://img.shields.io/badge/PostgreSQL-pgvector-336791?logo=postgresql&logoColor=white)

**AgentEval** is a framework-agnostic Python SDK, CLI, and side-by-side trace comparison dashboard for benchmarking LLM agents across models on accuracy, tool-calling trajectory, semantic similarity, latency, and token cost.

![AgentEval Side-by-Side Trace Comparison Dashboard](./docs/screenshots/dashboard.png)

## Why AgentEval?

Shipping an LLM agent without structured evals means guessing whenever you swap models, tweak prompts, or add tools. AgentEval lets you define declarative YAML task suites, run them across cloud and local models (`claude-3-5-sonnet`, `gpt-4o-mini`, `llama-3.1-8b-local`), score every execution trace deterministically, and inspect step-by-step tool chains side-by-side in one dashboard.

## Key Features

- **Declarative Task Suites (`examples/tasks.yaml`):** Define prompts, reference outputs, expected tool trajectories, required keywords, and latency/cost budgets in YAML or Python.
- **Deterministic & Semantic Evaluators (`src/agenteval/evaluators.py`):**
  - `SemanticSimilarityEvaluator` (384-dim cosine similarity compatible with PostgreSQL `pgvector` HNSW indexes)
  - `ToolTrajectoryEvaluator` (precision/recall F1 over expected vs actual tool/retrieval calls)
  - `SubstringEvaluator` & `ExactMatchEvaluator`
  - `LatencyBudgetEvaluator` & `CostBudgetEvaluator`
- **Framework-Agnostic Tracing & Adapters (`src/agenteval/tracer.py`, `adapters.py`):**
  - `@trace_agent` decorator and `TraceContext` for any Python function
  - Built-in adapters for **LangChain**, **LlamaIndex**, and [**LocalRAG**](https://github.com/abbdullah-alt/LocalRAG)
- **Side-by-Side Trace Dashboard (`dashboard/` + FastAPI):**
  - Model leaderboard comparing pass rate, overall score, semantic similarity, tool F1, avg latency, and total USD cost
  - Side-by-side Model A vs Model B trace diff showing every `thought`, `tool`, `retrieval`, and `llm` step
  - One-click **Run Benchmark** trigger directly from the UI
- **Production Storage:** PostgreSQL + `pgvector` schema (`db/schema.sql`) + Docker Compose stack, with zero-config local SQLite fallback (`.agenteval/traces.db`).

## Architecture

```mermaid
flowchart LR
  YAML[examples/tasks.yaml] --> RUN[EvalRunner + CLI]
  AD[LangChain / LlamaIndex / LocalRAG] --> TR[TraceContext & @trace_agent]
  TR --> RUN
  RUN --> EV[Evaluators: Semantic, Tool F1, Budget]
  EV --> DB[(SQLite Local / PostgreSQL + pgvector)]
  DB --> API[FastAPI /api/runs]
  API --> UI[React Side-by-Side Trace Dashboard]
```

## Quick Start

```bash
git clone https://github.com/abbdullah-alt/agenteval.git
cd agenteval

# 1. Install the Python SDK & CLI
pip install -e ".[dev]"

# 2. Run a multi-model benchmark from the CLI
agenteval run examples/tasks.yaml

# 3. Build the React dashboard & launch the server
cd dashboard && npm install && npm run build && cd ..
agenteval serve --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) to compare traces side-by-side.

### Docker Compose (PostgreSQL + pgvector)

```bash
docker compose up --build
```

### Run Tests

```bash
pytest -v
```

## License

MIT

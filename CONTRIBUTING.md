# Contributing to AgentEval

Contributions are welcome — especially new evaluators, agent framework adapters, and benchmark datasets.

## Local Setup

```bash
pip install -e ".[dev]"
pytest -v
```

## Dashboard Development

```bash
cd dashboard
npm install
npm run dev
```

## Adding a Custom Evaluator

1. Subclass `Evaluator` in `src/agenteval/evaluators.py`.
2. Return a deterministic `MetricScore(name=..., score=0.0..1.0, passed=..., reason=...)`.
3. Add unit tests in `tests/test_evaluators.py` and verify with `pytest -v`.

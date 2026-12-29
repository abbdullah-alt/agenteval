"""Unit tests for AgentEval evaluators, embeddings, and cost pricing."""

from agenteval.evaluators import (
    CostBudgetEvaluator,
    ExactMatchEvaluator,
    LatencyBudgetEvaluator,
    SemanticSimilarityEvaluator,
    SubstringEvaluator,
    ToolTrajectoryEvaluator,
    compute_text_embedding,
    cosine_similarity,
)
from agenteval.models import AgentTrace, EvalTask, TraceStep
from agenteval.pricing import estimate_cost_usd


def _sample_task() -> EvalTask:
    return EvalTask(
        id="t1",
        name="Refund Check",
        prompt="Does an 11-day order qualify for EU refund?",
        expected_output="Yes, EU law provides a 14-day right of withdrawal.",
        expected_tools=["localrag_search", "order_lookup"],
        required_keywords=["14-day", "withdrawal"],
        max_latency_ms=2000.0,
        max_cost_usd=0.01,
    )


def _sample_trace(output: str, tools: list[str], latency_ms: float = 800.0) -> AgentTrace:
    steps = [
        TraceStep(step_index=i, step_type="tool", name=tool, latency_ms=120.0)
        for i, tool in enumerate(tools)
    ]
    return AgentTrace(
        run_id="r1",
        task_id="t1",
        task_name="Refund Check",
        model="gpt-4o-mini",
        prompt="Does an 11-day order qualify for EU refund?",
        output=output,
        expected_output="Yes, EU law provides a 14-day right of withdrawal.",
        steps=steps,
        latency_ms=latency_ms,
        prompt_tokens=400,
        completion_tokens=100,
        cost_usd=estimate_cost_usd("gpt-4o-mini", 400, 100),
    )


def test_pricing_local_vs_cloud() -> None:
    assert estimate_cost_usd("llama-3.1-8b-local", 5000, 2000) == 0.0
    assert estimate_cost_usd("ollama/llama3.1", 5000, 2000) == 0.0
    assert estimate_cost_usd("gpt-4o-mini", 1_000_000, 0) == 0.15
    assert estimate_cost_usd("claude-3-5-sonnet", 0, 1_000_000) == 15.0


def test_embedding_and_semantic_similarity() -> None:
    v1 = compute_text_embedding("EU 14-day right of withdrawal for online returns")
    v2 = compute_text_embedding("Online returns qualify under the EU 14-day right of withdrawal")
    v3 = compute_text_embedding("Quantum chromodynamics lattice gauge theory")
    assert len(v1) == 384
    assert cosine_similarity(v1, v2) > cosine_similarity(v1, v3)


def test_evaluators_pass_and_fail_deterministically() -> None:
    task = _sample_task()
    good = _sample_trace(
        "Yes, EU law provides a 14-day right of withdrawal.",
        ["localrag_search", "order_lookup"],
        latency_ms=800.0,
    )
    assert ExactMatchEvaluator().evaluate(task, good).passed is True
    assert SubstringEvaluator().evaluate(task, good).score == 1.0
    assert ToolTrajectoryEvaluator().evaluate(task, good).score == 1.0
    assert SemanticSimilarityEvaluator().evaluate(task, good).score == 1.0
    assert LatencyBudgetEvaluator().evaluate(task, good).passed is True
    assert CostBudgetEvaluator().evaluate(task, good).passed is True

    weak = _sample_trace("No idea.", ["localrag_search"], latency_ms=3500.0)
    assert ExactMatchEvaluator().evaluate(task, weak).passed is False
    assert SubstringEvaluator().evaluate(task, weak).score == 0.0
    assert ToolTrajectoryEvaluator().evaluate(task, weak).score < 1.0
    assert LatencyBudgetEvaluator().evaluate(task, weak).passed is False

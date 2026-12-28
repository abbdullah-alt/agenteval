"""Dataset loader and multi-model benchmark runner for AgentEval."""

from __future__ import annotations

from pathlib import Path
from typing import Callable
from uuid import uuid4

import yaml

from agenteval.evaluators import Evaluator, default_evaluators
from agenteval.models import (
    AgentTrace,
    BenchmarkRun,
    EvalDataset,
    EvalTask,
    ModelSummary,
)
from agenteval.storage import TraceStore
from agenteval.tracer import TraceContext

AgentCallable = Callable[[EvalTask, str, str], AgentTrace]


def load_dataset(path: str | Path) -> EvalDataset:
    """Load an EvalDataset from a YAML or JSON file."""
    raw_text = Path(path).read_text(encoding="utf-8")
    data = yaml.safe_load(raw_text)
    return EvalDataset.model_validate(data)


def builtin_demo_agent(task: EvalTask, model: str, run_id: str) -> AgentTrace:
    """Deterministic multi-model reference agent for zero-key local benchmarking.

    Simulates realistic latency, token, tool-trajectory, and accuracy tradeoffs across
    cloud frontier models (`claude-3-5-sonnet`, `gpt-4o-mini`) and local Ollama models
    (`llama-3.1-8b-local`) so developers can benchmark and inspect side-by-side traces
    immediately without API keys.
    """
    ctx = TraceContext(
        run_id=run_id,
        task_id=task.id,
        task_name=task.name,
        model=model,
        prompt=task.prompt,
        expected_output=task.expected_output,
    )

    m = model.lower()
    if "claude" in m:
        base_lat = 1120.0
        p_tok, c_tok = 680, 210
        tools_to_call = list(task.expected_tools)
        output = task.expected_output
    elif "gpt-4o-mini" in m or "flash" in m:
        base_lat = 610.0
        p_tok, c_tok = 540, 165
        tools_to_call = list(task.expected_tools)
        output = task.expected_output
    else:
        # Local 8B model: zero cost, fast, occasionally skips a secondary verification tool
        base_lat = 890.0
        p_tok, c_tok = 520, 150
        tools_to_call = task.expected_tools[:1] if len(task.expected_tools) > 1 else list(task.expected_tools)
        words = task.expected_output.split()
        output = " ".join(words[: max(6, int(len(words) * 0.78))])

    ctx.record_step(
        "thought",
        "plan_execution",
        input_text=task.prompt,
        output_text=f"Decomposed task '{task.name}' into {len(tools_to_call)} tool step(s).",
        latency_ms=round(base_lat * 0.14, 2),
        tokens=45,
    )

    for idx, tool_name in enumerate(tools_to_call):
        step_type = "retrieval" if "rag" in tool_name or "search" in tool_name else "tool"
        ctx.record_step(
            step_type,
            tool_name,
            input_text=f"query={task.prompt[:64]}",
            output_text=f"{tool_name} returned grounded context chunk #{idx + 1}.",
            latency_ms=round(base_lat * 0.32, 2),
            tokens=120,
        )

    ctx.record_step(
        "llm",
        f"{model}:synthesize",
        input_text=f"Synthesize final answer using {len(tools_to_call)} tool output(s).",
        output_text=output,
        latency_ms=round(base_lat * 0.42, 2),
        tokens=c_tok,
    )

    ctx.add_tokens(prompt_tokens=p_tok, completion_tokens=c_tok)
    return ctx.finalize(output, override_latency_ms=base_lat)


class EvalRunner:
    """Runs an EvalDataset across multiple models, scores traces, and persists results."""

    def __init__(
        self,
        *,
        evaluators: list[Evaluator] | None = None,
        store: TraceStore | None = None,
    ) -> None:
        self.evaluators = evaluators or default_evaluators()
        self.store = store

    def run(
        self,
        dataset: EvalDataset,
        models: list[str],
        *,
        run_name: str | None = None,
        agent_fn: AgentCallable | None = None,
    ) -> BenchmarkRun:
        run_id = str(uuid4())
        executor = agent_fn or builtin_demo_agent
        traces: list[AgentTrace] = []

        for model in models:
            for task in dataset.tasks:
                trace = executor(task, model, run_id)
                scores = [ev.evaluate(task, trace) for ev in self.evaluators]
                trace.scores = scores
                trace.overall_score = round(
                    sum(s.score for s in scores) / max(1, len(scores)), 4
                )
                trace.passed = all(s.passed for s in scores)
                traces.append(trace)

        summaries = self._summarize(models, traces)
        benchmark = BenchmarkRun(
            id=run_id,
            name=run_name or f"{dataset.name} ({len(models)} models)",
            dataset_name=dataset.name,
            models=models,
            summaries=summaries,
            traces=traces,
        )
        if self.store is not None:
            self.store.save_run(benchmark)
        return benchmark

    @staticmethod
    def _summarize(models: list[str], traces: list[AgentTrace]) -> list[ModelSummary]:
        summaries: list[ModelSummary] = []
        for model in models:
            m_traces = [t for t in traces if t.model == model]
            total = len(m_traces)
            passed = sum(1 for t in m_traces if t.passed)
            avg_score = round(sum(t.overall_score for t in m_traces) / max(1, total), 4)
            sem_scores = [
                s.score
                for t in m_traces
                for s in t.scores
                if s.name == "semantic_similarity"
            ]
            tool_scores = [
                s.score
                for t in m_traces
                for s in t.scores
                if s.name == "tool_trajectory_f1"
            ]
            avg_lat = round(sum(t.latency_ms for t in m_traces) / max(1, total), 1)
            total_tok = sum(t.prompt_tokens + t.completion_tokens for t in m_traces)
            total_cost = round(sum(t.cost_usd for t in m_traces), 6)

            summaries.append(
                ModelSummary(
                    model=model,
                    tasks_total=total,
                    tasks_passed=passed,
                    pass_rate=round(passed / max(1, total), 4),
                    avg_score=avg_score,
                    avg_semantic_score=round(
                        sum(sem_scores) / max(1, len(sem_scores)), 4
                    ),
                    avg_tool_f1=round(
                        sum(tool_scores) / max(1, len(tool_scores)), 4
                    ),
                    avg_latency_ms=avg_lat,
                    total_tokens=total_tok,
                    total_cost_usd=total_cost,
                )
            )
        return summaries

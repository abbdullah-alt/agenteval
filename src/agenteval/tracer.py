"""Framework-agnostic agent execution tracer (@trace_agent and TraceContext)."""

from __future__ import annotations

import functools
import time
from contextlib import contextmanager
from typing import Any, Callable, Iterator

from agenteval.models import AgentTrace, StepType, TraceStep
from agenteval.pricing import estimate_cost_usd


class TraceContext:
    """Captures structured steps, latency, tokens, and cost for a single agent run."""

    def __init__(
        self,
        *,
        run_id: str,
        task_id: str,
        task_name: str,
        model: str,
        prompt: str,
        expected_output: str = "",
    ) -> None:
        self.run_id = run_id
        self.task_id = task_id
        self.task_name = task_name
        self.model = model
        self.prompt = prompt
        self.expected_output = expected_output
        self.steps: list[TraceStep] = []
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self._start_ns = time.perf_counter_ns()

    def record_step(
        self,
        step_type: StepType,
        name: str,
        *,
        input_text: str = "",
        output_text: str = "",
        latency_ms: float = 0.0,
        tokens: int = 0,
    ) -> TraceStep:
        step = TraceStep(
            step_index=len(self.steps),
            step_type=step_type,
            name=name,
            input_text=input_text,
            output_text=output_text,
            latency_ms=round(latency_ms, 2),
            tokens=tokens,
        )
        self.steps.append(step)
        return step

    @contextmanager
    def step(
        self, step_type: StepType, name: str, input_text: str = ""
    ) -> Iterator[dict[str, Any]]:
        """Context manager that times a tool, retrieval, thought, or LLM step."""
        meta: dict[str, Any] = {"output_text": "", "tokens": 0}
        t0 = time.perf_counter_ns()
        try:
            yield meta
        finally:
            elapsed_ms = (time.perf_counter_ns() - t0) / 1_000_000.0
            self.record_step(
                step_type,
                name,
                input_text=input_text,
                output_text=str(meta.get("output_text", "")),
                latency_ms=elapsed_ms,
                tokens=int(meta.get("tokens", 0)),
            )

    def add_tokens(self, prompt_tokens: int = 0, completion_tokens: int = 0) -> None:
        self.prompt_tokens += max(0, prompt_tokens)
        self.completion_tokens += max(0, completion_tokens)

    def finalize(self, output: str, override_latency_ms: float | None = None) -> AgentTrace:
        elapsed_ms = (
            override_latency_ms
            if override_latency_ms is not None
            else (time.perf_counter_ns() - self._start_ns) / 1_000_000.0
        )
        cost = estimate_cost_usd(self.model, self.prompt_tokens, self.completion_tokens)
        return AgentTrace(
            run_id=self.run_id,
            task_id=self.task_id,
            task_name=self.task_name,
            model=self.model,
            prompt=self.prompt,
            output=output,
            expected_output=self.expected_output,
            steps=list(self.steps),
            latency_ms=round(elapsed_ms, 2),
            prompt_tokens=self.prompt_tokens,
            completion_tokens=self.completion_tokens,
            cost_usd=cost,
        )


def trace_agent(model: str = "custom-agent") -> Callable[[Callable[..., str]], Callable[..., AgentTrace]]:
    """Decorator that wraps any Python agent callable and returns an AgentTrace."""

    def decorator(fn: Callable[..., str]) -> Callable[..., AgentTrace]:
        @functools.wraps(fn)
        def wrapper(
            prompt: str,
            *,
            run_id: str = "ad-hoc",
            task_id: str = "task-1",
            task_name: str = "Ad-hoc Task",
            expected_output: str = "",
            **kwargs: Any,
        ) -> AgentTrace:
            ctx = TraceContext(
                run_id=run_id,
                task_id=task_id,
                task_name=task_name,
                model=model,
                prompt=prompt,
                expected_output=expected_output,
            )
            with ctx.step("llm", fn.__name__, input_text=prompt) as meta:
                output = fn(prompt, tracer=ctx, **kwargs) if "tracer" in fn.__code__.co_varnames else fn(prompt, **kwargs)
                meta["output_text"] = output
                est_tokens = max(1, len(output.split()) * 2)
                meta["tokens"] = est_tokens
                ctx.add_tokens(prompt_tokens=max(1, len(prompt.split()) * 2), completion_tokens=est_tokens)
            return ctx.finalize(output)

        return wrapper

    return decorator

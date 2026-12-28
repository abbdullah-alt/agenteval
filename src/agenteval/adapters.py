"""Framework-agnostic adapters for LangChain, LlamaIndex, and LocalRAG."""

from __future__ import annotations

import time
from typing import Any, Callable

import httpx

from agenteval.models import AgentTrace, EvalTask
from agenteval.tracer import TraceContext


class LangChainTraceAdapter:
    """Lightweight callback/wrapper adapter for LangChain Runnable / AgentExecutor objects.

    Captures tool invocations and LLM responses without requiring langchain at import time.
    """

    def __init__(self, runnable: Any, model: str = "gpt-4o-mini") -> None:
        self.runnable = runnable
        self.model = model

    def __call__(self, task: EvalTask, model: str, run_id: str) -> AgentTrace:
        ctx = TraceContext(
            run_id=run_id,
            task_id=task.id,
            task_name=task.name,
            model=model or self.model,
            prompt=task.prompt,
            expected_output=task.expected_output,
        )
        t0 = time.perf_counter_ns()
        result = self.runnable.invoke({"input": task.prompt})
        elapsed_ms = (time.perf_counter_ns() - t0) / 1_000_000.0

        if isinstance(result, dict):
            output = str(result.get("output") or result.get("content") or result)
            for action, obs in result.get("intermediate_steps", []):
                tool_name = getattr(action, "tool", "langchain_tool")
                tool_input = str(getattr(action, "tool_input", ""))
                ctx.record_step(
                    "tool",
                    str(tool_name),
                    input_text=tool_input,
                    output_text=str(obs),
                    latency_ms=round(elapsed_ms * 0.25, 2),
                )
        else:
            output = str(getattr(result, "content", result))

        ctx.record_step(
            "llm",
            "langchain_runnable",
            input_text=task.prompt,
            output_text=output,
            latency_ms=elapsed_ms,
        )
        ctx.add_tokens(
            prompt_tokens=max(1, len(task.prompt.split()) * 2),
            completion_tokens=max(1, len(output.split()) * 2),
        )
        return ctx.finalize(output)


class LlamaIndexTraceAdapter:
    """Adapter wrapping any LlamaIndex QueryEngine or AgentRunner (`.query()` / `.chat()`)."""

    def __init__(self, engine: Any, model: str = "gpt-4o-mini") -> None:
        self.engine = engine
        self.model = model

    def __call__(self, task: EvalTask, model: str, run_id: str) -> AgentTrace:
        ctx = TraceContext(
            run_id=run_id,
            task_id=task.id,
            task_name=task.name,
            model=model or self.model,
            prompt=task.prompt,
            expected_output=task.expected_output,
        )
        t0 = time.perf_counter_ns()
        response = (
            self.engine.query(task.prompt)
            if hasattr(self.engine, "query")
            else self.engine.chat(task.prompt)
        )
        elapsed_ms = (time.perf_counter_ns() - t0) / 1_000_000.0

        source_nodes = getattr(response, "source_nodes", []) or []
        for idx, node in enumerate(source_nodes):
            text = getattr(node, "text", str(node))[:160]
            ctx.record_step(
                "retrieval",
                f"llamaindex_node_{idx + 1}",
                input_text=task.prompt,
                output_text=text,
                latency_ms=round(elapsed_ms * 0.2, 2),
            )

        output = str(getattr(response, "response", response))
        ctx.record_step(
            "llm",
            "llamaindex_synthesize",
            input_text=task.prompt,
            output_text=output,
            latency_ms=elapsed_ms,
        )
        ctx.add_tokens(
            prompt_tokens=max(1, len(task.prompt.split()) * 2),
            completion_tokens=max(1, len(output.split()) * 2),
        )
        return ctx.finalize(output)


class LocalRAGAdapter:
    """Direct adapter for LocalRAG FastAPI (`POST /query`) or in-process RAG callable."""

    def __init__(
        self,
        *,
        base_url: str = "http://localhost:8000",
        local_callable: Callable[[str], dict[str, Any]] | None = None,
        model: str = "llama-3.1-8b-local",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.local_callable = local_callable
        self.model = model

    def __call__(self, task: EvalTask, model: str, run_id: str) -> AgentTrace:
        ctx = TraceContext(
            run_id=run_id,
            task_id=task.id,
            task_name=task.name,
            model=model or self.model,
            prompt=task.prompt,
            expected_output=task.expected_output,
        )
        t0 = time.perf_counter_ns()
        if self.local_callable is not None:
            payload = self.local_callable(task.prompt)
        else:
            resp = httpx.post(
                f"{self.base_url}/query",
                json={"question": task.prompt, "top_k": 5},
                timeout=30.0,
            )
            resp.raise_for_status()
            payload = resp.json()
        elapsed_ms = (time.perf_counter_ns() - t0) / 1_000_000.0

        sources = payload.get("sources") or payload.get("chunks") or []
        ctx.record_step(
            "retrieval",
            "localrag_search",
            input_text=task.prompt,
            output_text=f"Retrieved {len(sources)} hybrid BM25+vector chunk(s).",
            latency_ms=round(elapsed_ms * 0.35, 2),
        )

        output = str(payload.get("answer") or payload.get("output") or "")
        ctx.record_step(
            "llm",
            "localrag_ollama",
            input_text=task.prompt,
            output_text=output,
            latency_ms=round(elapsed_ms * 0.65, 2),
        )
        ctx.add_tokens(
            prompt_tokens=max(1, len(task.prompt.split()) * 2),
            completion_tokens=max(1, len(output.split()) * 2),
        )
        return ctx.finalize(output)

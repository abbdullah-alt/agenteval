"""Integration tests for EvalRunner, TraceStore, Tracer, and framework adapters."""

from pathlib import Path

from agenteval.adapters import (
    LangChainTraceAdapter,
    LlamaIndexTraceAdapter,
    LocalRAGAdapter,
)
from agenteval.models import EvalDataset, EvalTask
from agenteval.runner import EvalRunner, load_dataset
from agenteval.storage import TraceStore
from agenteval.tracer import trace_agent


def test_load_example_dataset_and_run_benchmark(tmp_path: Path) -> None:
    ds_path = Path(__file__).resolve().parents[1] / "examples" / "tasks.yaml"
    dataset = load_dataset(ds_path)
    assert len(dataset.tasks) == 4

    store = TraceStore(tmp_path / "traces.db")
    runner = EvalRunner(store=store)
    run = runner.run(dataset, ["claude-3-5-sonnet", "gpt-4o-mini", "llama-3.1-8b-local"])

    assert len(run.summaries) == 3
    assert len(run.traces) == 12
    loaded = store.get_run(run.id)
    assert loaded is not None
    assert loaded.id == run.id


def test_trace_agent_decorator_and_adapters() -> None:
    @trace_agent(model="gpt-4o-mini")
    def simple_agent(prompt: str, tracer) -> str:
        with tracer.step("tool", "calculator", input_text=prompt) as meta:
            meta["output_text"] = "324"
        return "Net MRR delta is +$324."

    trace = simple_agent("Compute MRR")
    assert trace.model == "gpt-4o-mini"
    assert any(s.name == "calculator" for s in trace.steps)

    task = EvalTask(
        id="rag-1",
        name="LocalRAG Test",
        prompt="Explain RRF",
        expected_output="Reciprocal Rank Fusion combines BM25 and dense vectors.",
        expected_tools=["localrag_search"],
    )

    # LocalRAG adapter
    rag_adapter = LocalRAGAdapter(
        local_callable=lambda q: {
            "answer": "Reciprocal Rank Fusion combines BM25 and dense vectors.",
            "sources": [{"id": "doc-1"}],
        }
    )
    rag_trace = rag_adapter(task, "llama-3.1-8b-local", "run-1")
    assert rag_trace.cost_usd == 0.0
    assert any(s.name == "localrag_search" for s in rag_trace.steps)

    # LangChain adapter mock
    class FakeRunnable:
        def invoke(self, payload: dict) -> dict:
            return {"output": "Reciprocal Rank Fusion combines BM25 and dense vectors."}

    lc_trace = LangChainTraceAdapter(FakeRunnable())(task, "gpt-4o-mini", "run-1")
    assert "Reciprocal Rank Fusion" in lc_trace.output

    # LlamaIndex adapter mock
    class FakeEngine:
        def query(self, q: str):
            class Resp:
                response = "Reciprocal Rank Fusion combines BM25 and dense vectors."
                source_nodes = ["chunk-1"]

            return Resp()

    li_trace = LlamaIndexTraceAdapter(FakeEngine())(task, "gpt-4o-mini", "run-1")
    assert any(s.step_type == "retrieval" for s in li_trace.steps)
    assert isinstance(EvalDataset(name="mini", tasks=[task]), EvalDataset)

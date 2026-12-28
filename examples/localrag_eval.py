"""Example: Benchmarking LocalRAG with AgentEval."""

from pathlib import Path

from agenteval import EvalRunner, TraceStore, load_dataset
from agenteval.adapters import LocalRAGAdapter
from agenteval.exporters import export_run_markdown


def main() -> None:
    dataset = load_dataset(Path(__file__).parent / "tasks.yaml")
    adapter = LocalRAGAdapter(base_url="http://localhost:8000", model="llama-3.1-8b-local")
    runner = EvalRunner(store=TraceStore(".agenteval/traces.db"))
    run = runner.run(
        dataset,
        models=["llama-3.1-8b-local"],
        run_name="LocalRAG Hybrid Retrieval Eval",
        agent_fn=adapter,
    )
    print(export_run_markdown(run))


if __name__ == "__main__":
    main()

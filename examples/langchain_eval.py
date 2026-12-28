"""Example: Benchmarking a LangChain Runnable with AgentEval."""

from pathlib import Path

from agenteval import EvalRunner, load_dataset
from agenteval.adapters import LangChainTraceAdapter


class DemoLangChainRunnable:
    """Minimal stand-in implementing LangChain's `.invoke()` interface."""

    def invoke(self, payload: dict) -> dict:
        prompt = payload.get("input", "")
        return {
            "output": f"Processed agent request: {prompt}",
            "intermediate_steps": [],
        }


def main() -> None:
    dataset = load_dataset(Path(__file__).parent / "tasks.yaml")
    adapter = LangChainTraceAdapter(DemoLangChainRunnable(), model="gpt-4o-mini")
    run = EvalRunner().run(
        dataset,
        models=["gpt-4o-mini"],
        run_name="LangChain Adapter Example",
        agent_fn=adapter,
    )
    for summary in run.summaries:
        print(summary.model, f"pass_rate={summary.pass_rate:.0%}", f"cost=${summary.total_cost_usd:.5f}")


if __name__ == "__main__":
    main()

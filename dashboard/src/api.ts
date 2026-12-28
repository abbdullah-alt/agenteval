import type { BenchmarkRun } from "./types";

export async function listBenchmarkRuns(): Promise<BenchmarkRun[]> {
  const res = await fetch("/api/runs");
  if (!res.ok) {
    throw new Error(`Failed to fetch runs (${res.status})`);
  }
  return (await res.json()) as BenchmarkRun[];
}

export async function triggerDemoBenchmark(
  runName: string,
  models: string[] = ["claude-3-5-sonnet", "gpt-4o-mini", "llama-3.1-8b-local"]
): Promise<BenchmarkRun> {
  const res = await fetch("/api/runs/demo", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ run_name: runName, models }),
  });
  if (!res.ok) {
    throw new Error(`Failed to run benchmark (${res.status})`);
  }
  return (await res.json()) as BenchmarkRun;
}

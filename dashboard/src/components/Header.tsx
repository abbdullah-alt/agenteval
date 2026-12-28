import { Activity, Loader2, Play } from "lucide-react";
import type { BenchmarkRun } from "../types";

interface HeaderProps {
  runs: BenchmarkRun[];
  activeRunId: string;
  runningDemo: boolean;
  onSelectRun: (run: BenchmarkRun) => void;
  onTriggerBenchmark: () => void;
}

export function Header({
  runs,
  activeRunId,
  runningDemo,
  onSelectRun,
  onTriggerBenchmark,
}: HeaderProps) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
        <div className="flex items-center gap-3">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-slate-950 text-emerald-400">
            <Activity className="h-4.5 w-4.5" />
          </span>
          <div>
            <span className="text-base font-bold tracking-tight text-slate-950">
              AgentEval
            </span>
            <span className="ml-2 hidden rounded-md bg-slate-100 px-2 py-0.5 font-mono text-[11px] font-semibold text-slate-600 sm:inline-block">
              v1.0 • pgvector + SQLite
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {runs.length > 0 && (
            <select
              aria-label="Select benchmark run"
              value={activeRunId}
              onChange={(e) => {
                const found = runs.find((r) => r.id === e.target.value);
                if (found) onSelectRun(found);
              }}
              className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-800 focus:border-slate-900 focus:outline-none"
            >
              {runs.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name} ({r.created_at.slice(0, 10)})
                </option>
              ))}
            </select>
          )}

          <button
            type="button"
            disabled={runningDemo}
            onClick={onTriggerBenchmark}
            className="inline-flex items-center gap-1.5 rounded-lg bg-slate-950 px-3.5 py-2 text-xs font-semibold text-white transition-all hover:bg-slate-800 active:scale-[0.98] disabled:opacity-60"
          >
            {runningDemo ? (
              <>
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                Running...
              </>
            ) : (
              <>
                <Play className="h-3.5 w-3.5" />
                Run Benchmark
              </>
            )}
          </button>
        </div>
      </div>
    </header>
  );
}

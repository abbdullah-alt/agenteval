import { Clock, Coins, Sparkles, Wrench } from "lucide-react";
import type { BenchmarkRun } from "../types";

interface ModelLeaderboardProps {
  run: BenchmarkRun;
  taskCount: number;
}

export function ModelLeaderboard({ run, taskCount }: ModelLeaderboardProps) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
      <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-950">
            {run.name}
          </h1>
          <p className="mt-0.5 text-xs text-slate-500">
            Dataset: <span className="font-mono">{run.dataset_name}</span> •{" "}
            {run.models.length} models • {taskCount} agent tasks
          </p>
        </div>
        <div className="inline-flex items-center gap-2 rounded-lg bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-emerald-800">
          <Sparkles className="h-3.5 w-3.5" />
          LangChain • LlamaIndex • LocalRAG Compatible
        </div>
      </div>

      <div className="mt-5 overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-200 text-slate-500">
              <th className="pb-3 font-semibold">Model</th>
              <th className="pb-3 font-semibold">Pass Rate</th>
              <th className="pb-3 font-semibold">Overall Score</th>
              <th className="pb-3 font-semibold">Semantic Sim</th>
              <th className="pb-3 font-semibold">
                <span className="inline-flex items-center gap-1">
                  <Wrench className="h-3.5 w-3.5" /> Tool F1
                </span>
              </th>
              <th className="pb-3 font-semibold">
                <span className="inline-flex items-center gap-1">
                  <Clock className="h-3.5 w-3.5" /> Avg Latency
                </span>
              </th>
              <th className="pb-3 font-semibold">
                <span className="inline-flex items-center gap-1">
                  <Coins className="h-3.5 w-3.5" /> Total Cost
                </span>
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {run.summaries.map((s) => (
              <tr key={s.model} className="hover:bg-slate-50/70">
                <td className="py-3.5 font-mono font-bold text-slate-950">
                  {s.model}
                </td>
                <td className="py-3.5">
                  <span
                    className={`rounded-full px-2.5 py-0.5 font-mono font-semibold ${
                      s.pass_rate >= 0.75
                        ? "bg-emerald-100 text-emerald-800"
                        : "bg-amber-100 text-amber-800"
                    }`}
                  >
                    {s.tasks_passed}/{s.tasks_total} ({Math.round(s.pass_rate * 100)}%)
                  </span>
                </td>
                <td className="py-3.5">
                  <div className="flex items-center gap-2">
                    <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-100">
                      <div
                        className="h-full rounded-full bg-slate-900"
                        style={{ width: `${Math.round(s.avg_score * 100)}%` }}
                      />
                    </div>
                    <span className="font-mono font-semibold">
                      {(s.avg_score * 100).toFixed(1)}%
                    </span>
                  </div>
                </td>
                <td className="py-3.5 font-mono text-slate-700">
                  {(s.avg_semantic_score * 100).toFixed(1)}%
                </td>
                <td className="py-3.5 font-mono text-slate-700">
                  {(s.avg_tool_f1 * 100).toFixed(1)}%
                </td>
                <td className="py-3.5 font-mono text-slate-700">
                  {s.avg_latency_ms.toFixed(0)} ms
                </td>
                <td className="py-3.5 font-mono font-semibold text-slate-900">
                  ${s.total_cost_usd.toFixed(5)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

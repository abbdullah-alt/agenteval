import { CheckCircle2, XCircle } from "lucide-react";
import type { AgentTrace, TraceStep } from "../types";

function stepBadge(type: TraceStep["step_type"]) {
  switch (type) {
    case "tool":
      return "bg-indigo-100 text-indigo-800";
    case "retrieval":
      return "bg-emerald-100 text-emerald-800";
    case "llm":
      return "bg-slate-900 text-white";
    default:
      return "bg-amber-100 text-amber-800";
  }
}

interface TraceColumnProps {
  trace: AgentTrace | undefined;
  label: string;
}

export function TraceColumn({ trace, label }: TraceColumnProps) {
  if (!trace) {
    return (
      <div className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
        No trace found for {label}.
      </div>
    );
  }

  return (
    <div className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
      <div className="flex items-center justify-between border-b border-slate-200 bg-slate-50/70 px-5 py-4">
        <div>
          <span className="font-mono text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            {label}
          </span>
          <h3 className="font-mono text-base font-bold text-slate-950">{trace.model}</h3>
        </div>
        <div className="flex items-center gap-2">
          {trace.passed ? (
            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-1 text-xs font-semibold text-emerald-800">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Passed ({Math.round(trace.overall_score * 100)}%)
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 rounded-full bg-rose-100 px-2.5 py-1 text-xs font-semibold text-rose-800">
              <XCircle className="h-3.5 w-3.5" />
              Failed ({Math.round(trace.overall_score * 100)}%)
            </span>
          )}
        </div>
      </div>

      <div className="grid grid-cols-3 divide-x divide-slate-200 border-b border-slate-200 text-center text-xs">
        <div className="py-3">
          <div className="text-slate-500">Latency</div>
          <div className="mt-0.5 font-mono font-bold text-slate-900">
            {trace.latency_ms.toFixed(0)} ms
          </div>
        </div>
        <div className="py-3">
          <div className="text-slate-500">Tokens</div>
          <div className="mt-0.5 font-mono font-bold text-slate-900">
            {trace.prompt_tokens + trace.completion_tokens}
          </div>
        </div>
        <div className="py-3">
          <div className="text-slate-500">Cost</div>
          <div className="mt-0.5 font-mono font-bold text-slate-900">
            ${trace.cost_usd.toFixed(5)}
          </div>
        </div>
      </div>

      <div className="border-b border-slate-200 px-5 py-4">
        <div className="mb-2.5 text-xs font-semibold text-slate-500">
          Evaluator Breakdown
        </div>
        <div className="grid gap-2 sm:grid-cols-2">
          {trace.scores.map((s) => (
            <div
              key={s.name}
              className={`rounded-lg border px-3 py-2 text-xs ${
                s.passed
                  ? "border-emerald-200/80 bg-emerald-50/40"
                  : "border-rose-200/80 bg-rose-50/50"
              }`}
            >
              <div className="flex items-center justify-between font-mono font-semibold">
                <span className="text-slate-800">{s.name}</span>
                <span className={s.passed ? "text-emerald-700" : "text-rose-700"}>
                  {(s.score * 100).toFixed(0)}%
                </span>
              </div>
              <p className="mt-0.5 truncate text-[11px] text-slate-500" title={s.reason}>
                {s.reason}
              </p>
            </div>
          ))}
        </div>
      </div>

      <div className="flex-1 space-y-2.5 px-5 py-4">
        <div className="text-xs font-semibold text-slate-500">
          Execution Trace ({trace.steps.length} steps)
        </div>
        {trace.steps.map((step) => (
          <div
            key={step.step_index}
            className="rounded-xl border border-slate-200 bg-[#fafaf9] p-3"
          >
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span
                  className={`rounded px-2 py-0.5 font-mono text-[10px] font-semibold uppercase ${stepBadge(step.step_type)}`}
                >
                  {step.step_type}
                </span>
                <span className="font-mono text-xs font-bold text-slate-900">
                  {step.name}
                </span>
              </div>
              <span className="font-mono text-[11px] text-slate-500">
                {step.latency_ms.toFixed(0)}ms • {step.tokens} tok
              </span>
            </div>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-700">
              {step.output_text}
            </p>
          </div>
        ))}
      </div>

      <div className="border-t border-slate-200 bg-slate-50/60 px-5 py-4">
        <div className="text-xs font-semibold text-slate-500">Final Agent Output</div>
        <p className="mt-1.5 text-xs leading-relaxed text-slate-800">{trace.output}</p>
      </div>
    </div>
  );
}

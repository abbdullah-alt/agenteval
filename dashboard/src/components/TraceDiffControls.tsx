import { GitCompare, Layers } from "lucide-react";

interface TaskOption {
  id: string;
  name: string;
  prompt: string;
}

interface TraceDiffControlsProps {
  tasks: TaskOption[];
  models: string[];
  activeTaskId: string;
  leftModel: string;
  rightModel: string;
  onSelectTask: (taskId: string) => void;
  onSelectLeftModel: (model: string) => void;
  onSelectRightModel: (model: string) => void;
}

export function TraceDiffControls({
  tasks,
  models,
  activeTaskId,
  leftModel,
  rightModel,
  onSelectTask,
  onSelectLeftModel,
  onSelectRightModel,
}: TraceDiffControlsProps) {
  return (
    <div className="flex flex-col justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 lg:flex-row lg:items-center">
      <div className="flex items-center gap-2.5">
        <GitCompare className="h-5 w-5 text-emerald-600" />
        <div>
          <h2 className="text-base font-bold text-slate-950">
            Side-by-Side Trace Comparison
          </h2>
          <p className="text-xs text-slate-500">
            Inspect tool call chains, token budgets, and evaluator scores across models.
          </p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3 text-xs">
        <label className="flex items-center gap-2">
          <Layers className="h-3.5 w-3.5 text-slate-400" />
          <select
            aria-label="Select task"
            value={activeTaskId}
            onChange={(e) => onSelectTask(e.target.value)}
            className="rounded-lg border border-slate-200 bg-[#fafaf9] px-2.5 py-1.5 font-medium text-slate-800"
          >
            {tasks.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </select>
        </label>

        <select
          aria-label="Left model"
          value={leftModel}
          onChange={(e) => onSelectLeftModel(e.target.value)}
          className="rounded-lg border border-slate-200 bg-[#fafaf9] px-2.5 py-1.5 font-mono font-semibold text-slate-800"
        >
          {models.map((m) => (
            <option key={m} value={m}>
              A: {m}
            </option>
          ))}
        </select>

        <span className="font-semibold text-slate-400">vs</span>

        <select
          aria-label="Right model"
          value={rightModel}
          onChange={(e) => onSelectRightModel(e.target.value)}
          className="rounded-lg border border-slate-200 bg-[#fafaf9] px-2.5 py-1.5 font-mono font-semibold text-slate-800"
        >
          {models.map((m) => (
            <option key={m} value={m}>
              B: {m}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}

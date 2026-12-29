import { useEffect, useMemo, useState } from "react";
import { listBenchmarkRuns, triggerDemoBenchmark } from "./api";
import { Header } from "./components/Header";
import { ModelLeaderboard } from "./components/ModelLeaderboard";
import { TraceColumn } from "./components/TraceColumn";
import { TraceDiffControls } from "./components/TraceDiffControls";
import type { BenchmarkRun } from "./types";

export default function App() {
  const [runs, setRuns] = useState<BenchmarkRun[]>([]);
  const [selectedRunId, setSelectedRunId] = useState<string>("");
  const [selectedTaskId, setSelectedTaskId] = useState<string>("");
  const [leftModel, setLeftModel] = useState<string>("");
  const [rightModel, setRightModel] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(true);
  const [runningDemo, setRunningDemo] = useState<boolean>(false);

  function selectRun(run: BenchmarkRun) {
    setSelectedRunId(run.id);
    const taskIds = Array.from(new Set(run.traces.map((t) => t.task_id)));
    setSelectedTaskId(taskIds[0] ?? "");
    setLeftModel(run.models[0] ?? "");
    setRightModel(run.models[run.models.length - 1] ?? run.models[0] ?? "");
  }

  useEffect(() => {
    void (async () => {
      setLoading(true);
      try {
        const data = await listBenchmarkRuns();
        setRuns(data);
        if (data.length > 0) {
          selectRun(data[0]);
        }
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  async function handleTriggerBenchmark() {
    setRunningDemo(true);
    try {
      const created = await triggerDemoBenchmark(`Live Eval Run #${runs.length + 1}`);
      setRuns((prev) => [created, ...prev]);
      selectRun(created);
    } finally {
      setRunningDemo(false);
    }
  }

  const activeRun = useMemo(
    () => runs.find((r) => r.id === selectedRunId) ?? runs[0] ?? null,
    [runs, selectedRunId]
  );

  const tasks = useMemo(() => {
    if (!activeRun) return [];
    const map = new Map<string, { id: string; name: string; prompt: string }>();
    for (const t of activeRun.traces) {
      if (!map.has(t.task_id)) {
        map.set(t.task_id, { id: t.task_id, name: t.task_name, prompt: t.prompt });
      }
    }
    return Array.from(map.values());
  }, [activeRun]);

  const activeTask = tasks.find((t) => t.id === selectedTaskId) ?? tasks[0];
  const leftTrace = activeRun?.traces.find(
    (t) => t.task_id === activeTask?.id && t.model === leftModel
  );
  const rightTrace = activeRun?.traces.find(
    (t) => t.task_id === activeTask?.id && t.model === rightModel
  );

  return (
    <div className="min-h-screen bg-[#fafaf9] text-slate-900">
      <Header
        runs={runs}
        activeRunId={activeRun?.id ?? ""}
        runningDemo={runningDemo}
        onSelectRun={selectRun}
        onTriggerBenchmark={() => void handleTriggerBenchmark()}
      />

      <main className="mx-auto max-w-7xl space-y-8 px-6 py-8">
        {loading && !activeRun ? (
          <div className="flex items-center justify-center py-24 text-sm text-slate-500">
            Loading benchmark traces...
          </div>
        ) : !activeRun ? (
          <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center">
            <p className="text-sm text-slate-600">
              No benchmark runs yet. Click <strong>Run Benchmark</strong> to evaluate models.
            </p>
          </div>
        ) : (
          <>
            <ModelLeaderboard run={activeRun} taskCount={tasks.length} />

            <section className="space-y-4">
              <TraceDiffControls
                tasks={tasks}
                models={activeRun.models}
                activeTaskId={activeTask?.id ?? ""}
                leftModel={leftModel}
                rightModel={rightModel}
                onSelectTask={setSelectedTaskId}
                onSelectLeftModel={setLeftModel}
                onSelectRightModel={setRightModel}
              />

              {activeTask && (
                <div className="rounded-xl border border-slate-200 bg-white px-5 py-3.5 text-xs">
                  <span className="font-semibold text-slate-500">Prompt: </span>
                  <span className="text-slate-900">{activeTask.prompt}</span>
                </div>
              )}

              <div className="grid gap-6 lg:grid-cols-2">
                <TraceColumn trace={leftTrace} label="Model A" />
                <TraceColumn trace={rightTrace} label="Model B" />
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  );
}

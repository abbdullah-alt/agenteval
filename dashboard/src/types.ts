export interface TraceStep {
  step_index: number;
  step_type: "thought" | "tool" | "retrieval" | "llm";
  name: string;
  input_text: string;
  output_text: string;
  latency_ms: number;
  tokens: number;
}

export interface MetricScore {
  name: string;
  score: number;
  passed: boolean;
  reason: string;
}

export interface AgentTrace {
  id: string;
  run_id: string;
  task_id: string;
  task_name: string;
  model: string;
  prompt: string;
  output: string;
  expected_output: string;
  steps: TraceStep[];
  scores: MetricScore[];
  overall_score: number;
  passed: boolean;
  latency_ms: number;
  prompt_tokens: number;
  completion_tokens: number;
  cost_usd: number;
  created_at: string;
}

export interface ModelSummary {
  model: string;
  tasks_total: number;
  tasks_passed: number;
  pass_rate: number;
  avg_score: number;
  avg_semantic_score: number;
  avg_tool_f1: number;
  avg_latency_ms: number;
  total_tokens: number;
  total_cost_usd: number;
}

export interface BenchmarkRun {
  id: string;
  name: string;
  dataset_name: string;
  models: string[];
  summaries: ModelSummary[];
  traces: AgentTrace[];
  created_at: string;
}

-- AgentEval PostgreSQL + pgvector Schema (Production Deployment)
-- Requires: pgvector extension (pgvector/pgvector:pg16)

create extension if not exists "pgcrypto";
create extension if not exists "vector";

create table if not exists eval_runs (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  dataset_name text not null,
  models jsonb not null default '[]'::jsonb,
  summary jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists agent_traces (
  id uuid primary key default gen_random_uuid(),
  run_id uuid not null references eval_runs(id) on delete cascade,
  task_id text not null,
  task_name text not null,
  model text not null,
  prompt text not null,
  output text not null,
  expected_output text,
  passed boolean not null default false,
  overall_score double precision not null default 0.0,
  latency_ms double precision not null default 0.0,
  prompt_tokens integer not null default 0,
  completion_tokens integer not null default 0,
  cost_usd double precision not null default 0.0,
  scores jsonb not null default '[]'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists trace_steps (
  id uuid primary key default gen_random_uuid(),
  trace_id uuid not null references agent_traces(id) on delete cascade,
  step_index integer not null,
  step_type text not null check (step_type in ('thought', 'tool', 'retrieval', 'llm')),
  name text not null,
  input_text text not null default '',
  output_text text not null default '',
  latency_ms double precision not null default 0.0,
  tokens integer not null default 0
);

create table if not exists trace_embeddings (
  trace_id uuid primary key references agent_traces(id) on delete cascade,
  output_embedding vector(384) not null,
  expected_embedding vector(384),
  semantic_similarity double precision
);

create index if not exists idx_traces_run_task on agent_traces (run_id, task_id);
create index if not exists idx_steps_trace on trace_steps (trace_id, step_index);
create index if not exists idx_trace_embeddings_hnsw
  on trace_embeddings using hnsw (output_embedding vector_cosine_ops);

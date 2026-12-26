"""Pydantic v2 domain models for AgentEval datasets, traces, scores, and runs."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field

StepType = Literal["thought", "tool", "retrieval", "llm"]


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class EvalTask(BaseModel):
    """Single declarative benchmark task for an LLM agent."""

    id: str
    name: str
    prompt: str
    expected_output: str
    expected_tools: list[str] = Field(default_factory=list)
    required_keywords: list[str] = Field(default_factory=list)
    max_latency_ms: float = 4000.0
    max_cost_usd: float = 0.05
    tags: list[str] = Field(default_factory=list)


class EvalDataset(BaseModel):
    """Collection of tasks evaluated across one or more models."""

    name: str
    description: str = ""
    tasks: list[EvalTask]


class TraceStep(BaseModel):
    """One atomic step executed by an agent (thought, tool call, retrieval, or LLM call)."""

    step_index: int
    step_type: StepType
    name: str
    input_text: str = ""
    output_text: str = ""
    latency_ms: float = 0.0
    tokens: int = 0


class MetricScore(BaseModel):
    """Result from a single evaluator on a single agent trace."""

    name: str
    score: float = Field(ge=0.0, le=1.0)
    passed: bool
    reason: str = ""


class AgentTrace(BaseModel):
    """Complete structured trace and evaluation breakdown for one (task, model) run."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    run_id: str
    task_id: str
    task_name: str
    model: str
    prompt: str
    output: str
    expected_output: str = ""
    steps: list[TraceStep] = Field(default_factory=list)
    scores: list[MetricScore] = Field(default_factory=list)
    overall_score: float = 0.0
    passed: bool = False
    latency_ms: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0
    created_at: str = Field(default_factory=_utc_now_iso)


class ModelSummary(BaseModel):
    """Aggregate benchmark metrics for one model across all tasks in a run."""

    model: str
    tasks_total: int
    tasks_passed: int
    pass_rate: float
    avg_score: float
    avg_semantic_score: float
    avg_tool_f1: float
    avg_latency_ms: float
    total_tokens: int
    total_cost_usd: float


class BenchmarkRun(BaseModel):
    """Full multi-model benchmark run stored in SQLite or PostgreSQL+pgvector."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    dataset_name: str
    models: list[str]
    summaries: list[ModelSummary] = Field(default_factory=list)
    traces: list[AgentTrace] = Field(default_factory=list)
    created_at: str = Field(default_factory=_utc_now_iso)

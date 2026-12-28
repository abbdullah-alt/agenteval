"""Deterministic accuracy, tool-trajectory, semantic similarity, and budget evaluators."""

from __future__ import annotations

import hashlib
import math
import re
from abc import ABC, abstractmethod

from agenteval.models import AgentTrace, EvalTask, MetricScore

EMBEDDING_DIM = 384
_TOKEN_RE = re.compile(r"[a-z0-9_]+")


def compute_text_embedding(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """Deterministic 384-dim normalized bag-of-words + character-trigram vector.

    Compatible with PostgreSQL pgvector `vector(384)` columns for cosine similarity
    without requiring external embedding API keys during offline CI or local runs.
    """
    vec = [0.0] * dim
    tokens = _TOKEN_RE.findall(text.lower())
    features: list[str] = list(tokens)
    for tok in tokens:
        if len(tok) >= 3:
            for i in range(len(tok) - 2):
                features.append(f"3g:{tok[i : i + 3]}")

    if not features:
        return vec

    for feat in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        h = int.from_bytes(digest[:4], "little")
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[h % dim] += sign

    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0.0:
        vec = [v / norm for v in vec]
    return vec


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity clamped to [0.0, 1.0] for evaluation scoring."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    return round(max(0.0, min(1.0, (dot + 1.0) / 2.0 if dot < 0 else dot)), 4)


class Evaluator(ABC):
    name: str

    @abstractmethod
    def evaluate(self, task: EvalTask, trace: AgentTrace) -> MetricScore:
        """Score a single trace against its task specification."""


class ExactMatchEvaluator(Evaluator):
    name = "exact_match"

    def evaluate(self, task: EvalTask, trace: AgentTrace) -> MetricScore:
        norm_out = " ".join(trace.output.lower().split())
        norm_exp = " ".join(task.expected_output.lower().split())
        matched = norm_out == norm_exp
        return MetricScore(
            name=self.name,
            score=1.0 if matched else 0.0,
            passed=matched,
            reason="Exact normalized match" if matched else "Output differs from expected",
        )


class SubstringEvaluator(Evaluator):
    name = "keyword_coverage"

    def evaluate(self, task: EvalTask, trace: AgentTrace) -> MetricScore:
        keywords = task.required_keywords
        if not keywords:
            return MetricScore(
                name=self.name,
                score=1.0,
                passed=True,
                reason="No required keywords specified",
            )
        lower_out = trace.output.lower()
        hits = [kw for kw in keywords if kw.lower() in lower_out]
        score = round(len(hits) / len(keywords), 4)
        missing = [kw for kw in keywords if kw not in hits]
        return MetricScore(
            name=self.name,
            score=score,
            passed=score >= 0.8,
            reason=(
                f"Matched {len(hits)}/{len(keywords)} required keywords"
                if not missing
                else f"Missing keywords: {', '.join(missing)}"
            ),
        )


class ToolTrajectoryEvaluator(Evaluator):
    name = "tool_trajectory_f1"

    def evaluate(self, task: EvalTask, trace: AgentTrace) -> MetricScore:
        expected = [t.lower() for t in task.expected_tools]
        actual = [
            s.name.lower()
            for s in trace.steps
            if s.step_type in ("tool", "retrieval")
        ]
        if not expected:
            return MetricScore(
                name=self.name,
                score=1.0,
                passed=True,
                reason="No mandatory tool trajectory specified",
            )
        exp_set = set(expected)
        act_set = set(actual)
        tp = len(exp_set & act_set)
        precision = tp / len(act_set) if act_set else 0.0
        recall = tp / len(exp_set) if exp_set else 0.0
        f1 = (
            round(2 * precision * recall / (precision + recall), 4)
            if (precision + recall) > 0
            else 0.0
        )
        return MetricScore(
            name=self.name,
            score=f1,
            passed=f1 >= 0.75,
            reason=f"Expected {expected}, called {actual} (F1={f1:.2f})",
        )


class SemanticSimilarityEvaluator(Evaluator):
    name = "semantic_similarity"

    def __init__(self, threshold: float = 0.55) -> None:
        self.threshold = threshold

    def evaluate(self, task: EvalTask, trace: AgentTrace) -> MetricScore:
        if not task.expected_output.strip():
            return MetricScore(
                name=self.name,
                score=1.0,
                passed=True,
                reason="No reference output provided",
            )
        emb_out = compute_text_embedding(trace.output)
        emb_exp = compute_text_embedding(task.expected_output)
        sim = cosine_similarity(emb_out, emb_exp)
        return MetricScore(
            name=self.name,
            score=sim,
            passed=sim >= self.threshold,
            reason=f"Cosine similarity {sim:.2f} (threshold {self.threshold:.2f})",
        )


class LatencyBudgetEvaluator(Evaluator):
    name = "latency_budget"

    def evaluate(self, task: EvalTask, trace: AgentTrace) -> MetricScore:
        if trace.latency_ms <= task.max_latency_ms:
            return MetricScore(
                name=self.name,
                score=1.0,
                passed=True,
                reason=f"{trace.latency_ms:.0f}ms <= {task.max_latency_ms:.0f}ms budget",
            )
        ratio = max(0.0, min(1.0, task.max_latency_ms / max(trace.latency_ms, 1.0)))
        return MetricScore(
            name=self.name,
            score=round(ratio, 4),
            passed=False,
            reason=f"{trace.latency_ms:.0f}ms exceeded {task.max_latency_ms:.0f}ms budget",
        )


class CostBudgetEvaluator(Evaluator):
    name = "cost_budget"

    def evaluate(self, task: EvalTask, trace: AgentTrace) -> MetricScore:
        if trace.cost_usd <= task.max_cost_usd:
            return MetricScore(
                name=self.name,
                score=1.0,
                passed=True,
                reason=f"${trace.cost_usd:.5f} <= ${task.max_cost_usd:.4f} budget",
            )
        ratio = max(0.0, min(1.0, task.max_cost_usd / max(trace.cost_usd, 1e-9)))
        return MetricScore(
            name=self.name,
            score=round(ratio, 4),
            passed=False,
            reason=f"${trace.cost_usd:.5f} exceeded ${task.max_cost_usd:.4f} budget",
        )


def default_evaluators() -> list[Evaluator]:
    """Standard balanced evaluation suite for multi-step LLM agents."""
    return [
        SemanticSimilarityEvaluator(threshold=0.55),
        SubstringEvaluator(),
        ToolTrajectoryEvaluator(),
        LatencyBudgetEvaluator(),
        CostBudgetEvaluator(),
    ]

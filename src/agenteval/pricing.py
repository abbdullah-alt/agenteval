"""Deterministic per-million token pricing table for cloud & local LLM models."""

from __future__ import annotations

# (input_usd_per_1m_tokens, output_usd_per_1m_tokens)
MODEL_PRICING_USD_PER_1M: dict[str, tuple[float, float]] = {
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "claude-3-5-sonnet": (3.00, 15.00),
    "claude-3-5-haiku": (0.80, 4.00),
    "gemini-2.5-pro": (1.25, 10.00),
    "gemini-2.5-flash": (0.15, 0.60),
    "llama-3.1-8b-local": (0.0, 0.0),
    "qwen2.5-coder-7b-local": (0.0, 0.0),
    "ollama/llama3.1": (0.0, 0.0),
}

DEFAULT_PRICING: tuple[float, float] = (0.50, 1.50)


def estimate_cost_usd(
    model: str, prompt_tokens: int, completion_tokens: int
) -> float:
    """Compute exact USD cost for a trace given prompt and completion token counts."""
    normalized = model.strip().lower()
    if normalized.endswith("-local") or normalized.startswith("ollama/"):
        return 0.0
    in_rate, out_rate = MODEL_PRICING_USD_PER_1M.get(normalized, DEFAULT_PRICING)
    cost = (prompt_tokens * in_rate + completion_tokens * out_rate) / 1_000_000.0
    return round(cost, 6)

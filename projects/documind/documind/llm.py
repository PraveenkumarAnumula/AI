"""Everything about talking to Claude lives here.

Concepts in this file:
- The API client and your API key
- Request options: model, max_tokens, effort
- Refusal fallbacks: if the model declines a request for safety reasons,
  the API automatically retries it on another model (opt-in, server-side)
- Tokens and cost: every response reports how many tokens it used
"""

from dataclasses import dataclass
from typing import Any

import anthropic

from documind.config import Settings
from utils.config import get_env

# Server-side refusal fallback (beta feature). "default" lets Anthropic pick
# the right fallback model for each kind of refusal.
FALLBACK_BETA = "server-side-fallback-2026-07-01"
MODELS_WITH_FALLBACK = {
    "claude-opus-5-5",
    "claude-opus-5",
    "claude-sonnet-5-5",
    "claude-fable-5-2",
    "claude-fable-5-1",
}

# US dollars per 1 million tokens: (input, output). Check current prices at
# https://platform.claude.com/docs/en/about-claude/pricing
PRICES_PER_MILLION: dict[str, tuple[float, float]] = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


class MissingAPIKeyError(RuntimeError):
    """Raised when ANTHROPIC_API_KEY is not configured."""


def make_client() -> anthropic.Anthropic:
    """Create the API client, with a friendly error if the key is missing."""
    api_key = get_env("ANTHROPIC_API_KEY")
    if not api_key:
        raise MissingAPIKeyError(
            "ANTHROPIC_API_KEY is not set.\n"
            "  1. Create a key at https://platform.claude.com/settings/keys\n"
            "  2. Copy .env.example to .env in the project root\n"
            "  3. Paste the key after ANTHROPIC_API_KEY="
        )
    return anthropic.Anthropic(api_key=api_key)


def request_options(settings: Settings) -> dict[str, Any]:
    """Options shared by every request DocuMind sends."""
    options: dict[str, Any] = {
        "model": settings.model,
        "max_tokens": settings.max_tokens,
        "output_config": {"effort": settings.effort},
    }
    if settings.model in MODELS_WITH_FALLBACK:
        options["betas"] = [FALLBACK_BETA]
        options["fallbacks"] = "default"
    return options


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Estimated cost in USD, or None if we don't know the model's price."""
    prices = PRICES_PER_MILLION.get(model)
    if prices is None:
        return None
    input_price, output_price = prices
    return (input_tokens * input_price + output_tokens * output_price) / 1_000_000


@dataclass
class UsageTracker:
    """Adds up token usage across many requests (e.g. a whole chat session)."""

    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    requests: int = 0

    def add(self, usage: Any) -> None:
        """Record the `usage` object from an API response."""
        # Cached input tokens are billed differently but still count as input
        cached = (getattr(usage, "cache_read_input_tokens", 0) or 0) + (
            getattr(usage, "cache_creation_input_tokens", 0) or 0
        )
        self.input_tokens += usage.input_tokens + cached
        self.output_tokens += usage.output_tokens
        self.requests += 1

    @property
    def cost(self) -> float | None:
        return estimate_cost(self.model, self.input_tokens, self.output_tokens)

    def summary(self) -> str:
        cost = self.cost
        cost_text = f"~${cost:.4f}" if cost is not None else "unknown price"
        return (
            f"{self.requests} request(s) | {self.input_tokens:,} input + "
            f"{self.output_tokens:,} output tokens | {cost_text}"
        )

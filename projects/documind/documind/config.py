"""DocuMind settings, read from the project's .env file.

Change these in `.env` (not in code):
    DOCUMIND_MODEL=claude-opus-5-5     # which Claude model to use
    DOCUMIND_EFFORT=medium             # low | medium | high | xhigh | max
"""

from dataclasses import dataclass

from utils.config import get_env

DEFAULT_MODEL = "claude-opus-5-5"
DEFAULT_EFFORT = "medium"
VALID_EFFORTS = ("low", "medium", "high", "xhigh", "max")


@dataclass(frozen=True)
class Settings:
    model: str
    effort: str
    max_tokens: int = 64000  # an upper limit per reply, not a target


def load_settings() -> Settings:
    effort = get_env("DOCUMIND_EFFORT", DEFAULT_EFFORT) or DEFAULT_EFFORT
    if effort not in VALID_EFFORTS:
        raise ValueError(
            f"DOCUMIND_EFFORT={effort!r} is not valid. "
            f"Use one of: {', '.join(VALID_EFFORTS)}"
        )
    return Settings(
        model=get_env("DOCUMIND_MODEL", DEFAULT_MODEL) or DEFAULT_MODEL,
        effort=effort,
    )

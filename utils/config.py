"""Load settings from the project's `.env` file.

Usage (from any file in the project):

    from utils.config import get_env, require_env

    key = require_env("ANTHROPIC_API_KEY")   # raises a clear error if missing
    level = get_env("LOG_LEVEL", "INFO")     # falls back to a default
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Project root = the folder that contains this `utils` folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

# Load once, on import. Real environment variables win over values in .env.
load_dotenv(ENV_FILE, override=False)


def get_env(name: str, default: str | None = None) -> str | None:
    """Return an environment variable, or `default` if it is unset or empty."""
    value = os.getenv(name)
    return value if value else default


def require_env(name: str) -> str:
    """Return an environment variable, or raise a friendly error if missing."""
    value = get_env(name)
    if value is None:
        raise RuntimeError(
            f"{name} is not set. Copy .env.example to .env and add a value for {name}."
        )
    return value

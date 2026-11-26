"""Checks which API keys are configured in your .env file.

This is your first step before calling an LLM. It never prints the key itself.
"""

from utils.config import get_env

KEYS = ["ANTHROPIC_API_KEY", "OPENAI_API_KEY"]


def main() -> None:
    for key in KEYS:
        status = "set" if get_env(key) else "missing (add it to .env)"
        print(f"{key}: {status}")


if __name__ == "__main__":
    main()

"""Phase 2: summarize a document into clean, validated JSON.

Run it:
    uv run python -m documind.summarize path/to/notes.md
    uv run python -m documind.summarize path/to/notes.md --json   # raw JSON output

Try the sample: projects/documind/sample_docs/virtual_environments.md

Concepts: structured output with Pydantic (the model's reply is checked
against a schema), few-shot prompting, prompt templates, reading files.
"""

import argparse
from enum import StrEnum
from pathlib import Path

import anthropic
from pydantic import BaseModel, Field
from rich.console import Console
from rich.panel import Panel

from documind.config import Settings, load_settings
from documind.llm import (
    MissingAPIKeyError,
    UsageTracker,
    make_client,
    request_options,
)
from documind.prompts import SUMMARY_SYSTEM_PROMPT, build_summary_messages

console = Console()

SUPPORTED_SUFFIXES = {".txt", ".md", ".py", ".csv", ".json"}
MAX_CHARS = 400_000  # roughly 100k tokens; PDFs and bigger docs come in phase 3


class Difficulty(StrEnum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class DocumentSummary(BaseModel):
    """The shape we want back. The API guarantees the reply matches it."""

    title: str = Field(description="A short title for the document")
    summary: str = Field(description="2-4 sentence plain-language summary")
    key_points: list[str] = Field(description="The most important points, in order")
    tags: list[str] = Field(description="3-6 lowercase topic keywords")
    difficulty: Difficulty = Field(description="How advanced the material is")


class SummaryError(RuntimeError):
    """Raised when a summary can't be produced (bad file, refusal, etc.)."""


def read_document(path: Path) -> str:
    """Read a text document with clear errors for common mistakes."""
    if not path.exists():
        raise SummaryError(f"File not found: {path}")
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise SummaryError(
            f"Unsupported file type {path.suffix!r}. "
            f"Use one of: {', '.join(sorted(SUPPORTED_SUFFIXES))}"
        )
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise SummaryError(f"File is empty: {path}")
    if len(text) > MAX_CHARS:
        raise SummaryError(
            f"File is too long ({len(text):,} characters, limit {MAX_CHARS:,}). "
            "Split it into smaller files for now."
        )
    return text


def summarize_text(
    client: anthropic.Anthropic,
    settings: Settings,
    document: str,
    usage: UsageTracker | None = None,
) -> DocumentSummary:
    """Ask Claude for a structured summary and return it as a Pydantic object."""
    response = client.beta.messages.parse(
        **request_options(settings),
        system=SUMMARY_SYSTEM_PROMPT,
        messages=build_summary_messages(document),
        output_format=DocumentSummary,
    )
    if usage is not None:
        usage.add(response.usage)

    if response.stop_reason == "refusal":
        raise SummaryError("The model declined to summarize this document.")
    if response.stop_reason == "max_tokens":
        raise SummaryError(
            "The summary was cut off (max_tokens). Try a shorter document."
        )

    summary = response.parsed_output
    if summary is None:
        raise SummaryError("The model did not return a summary.")
    return summary


def show_summary(summary: DocumentSummary) -> None:
    points = "\n".join(f"  • {point}" for point in summary.key_points)
    body = (
        f"{summary.summary}\n\n[bold]Key points[/]\n{points}\n\n"
        f"[bold]Tags:[/] {', '.join(summary.tags)}   "
        f"[bold]Level:[/] {summary.difficulty.value}"
    )
    console.print(Panel(body, title=f"[bold cyan]{summary.title}[/]", expand=False))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize a document with Claude.")
    parser.add_argument(
        "file", type=Path, help="Path to a .txt/.md/.py/.csv/.json file"
    )
    parser.add_argument("--json", action="store_true", help="Print raw JSON instead")
    args = parser.parse_args(argv)

    try:
        document = read_document(args.file)
        settings = load_settings()
        client = make_client()
        usage = UsageTracker(model=settings.model)
        with console.status(f"Summarizing with {settings.model}..."):
            summary = summarize_text(client, settings, document, usage)
    except (SummaryError, MissingAPIKeyError, ValueError) as error:
        console.print(f"[red]{error}[/]")
        return 1
    except anthropic.APIError as error:
        console.print(f"[red]API error: {error}[/]")
        return 1

    if args.json:
        print(summary.model_dump_json(indent=2))
    else:
        show_summary(summary)
        console.print(f"[dim]{usage.summary()}[/]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

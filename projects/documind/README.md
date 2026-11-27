# 🧠 DocuMind

An AI assistant for your documents, built one GenAI skill at a time.

## Progress

| Phase | Feature | Status | Run it |
|---|---|---|---|
| 1 | Streaming chatbot | ✅ Done | `uv run python -m documind.chat` |
| 2 | Structured summaries (Pydantic) | ✅ Done | `uv run python -m documind.summarize <file>` |
| 3 | Embeddings + vector search (ChromaDB) | ⏳ Next | |
| 4 | RAG with citations | ⬜ | |
| 5 | Streamlit UI + memory | ⬜ | |
| 6 | Tools + agents | ⬜ | |
| 7 | Evaluation | ⬜ | |
| 8 | Guardrails | ⬜ | |
| 9 | FastAPI + Docker + CI | ⬜ | |
| 10 | LangChain comparison | ⬜ | |

## Setup (one time)

1. Get an API key at <https://platform.claude.com/settings/keys>, then set a
   monthly spend limit in the Console's billing settings.
2. In the **project root** (`python-ai-lab/`):
   ```powershell
   Copy-Item .env.example .env    # then open .env and paste your key
   uv sync
   ```

## Try it

```powershell
# Phase 1: chat (type /cost to see tokens and price, /exit to quit)
uv run python -m documind.chat

# Phase 2: summarize a document
uv run python -m documind.summarize projects/documind/sample_docs/virtual_environments.md
uv run python -m documind.summarize projects/documind/sample_docs/virtual_environments.md --json
```

## Settings (in `.env`)

| Variable | Default | Notes |
|---|---|---|
| `ANTHROPIC_API_KEY` | – | Required |
| `DOCUMIND_MODEL` | `claude-opus-5-5` | `claude-sonnet-5-5` or `claude-haiku-5-5` are cheaper for practice |
| `DOCUMIND_EFFORT` | `medium` | `low` = faster/cheaper, `high` = more careful |

## How it's built

```
documind/
├── config.py     # settings from .env
├── llm.py        # API client, shared request options, cost tracking
├── prompts.py    # all prompts in one place (system prompts, few-shot example)
├── chat.py       # phase 1: streaming multi-turn chat
└── summarize.py  # phase 2: structured output with a Pydantic schema
sample_docs/      # documents to experiment with
```

### What each phase teaches

**Phase 1: chat.py**
- *System prompt:* the assistant's role and rules (`prompts.CHAT_SYSTEM_PROMPT`).
- *Multi-turn:* the API is stateless, so the whole history is resent on every turn.
- *Streaming:* `messages.stream()` prints text as it's generated instead of after it's done.
- *Stop reasons:* `end_turn` (finished), `max_tokens` (cut off), `refusal` (declined).
- *Tokens and cost:* every response has `usage.input_tokens` / `usage.output_tokens`.
- *Refusal fallback:* if the model declines a request, the API retries it on
  another model automatically (`fallbacks="default"` in `llm.py`).

**Phase 2: summarize.py**
- *Structured output:* `messages.parse(output_format=DocumentSummary)` makes the
  reply match a Pydantic schema, so you get a real Python object, not free text.
- *Few-shot prompting:* `prompts.build_summary_messages` shows the model one
  worked example before the real document.

## Experiments to try

1. Change `CHAT_SYSTEM_PROMPT` to make DocuMind answer like a pirate, or only in bullet points.
2. Add a `reading_time_minutes: int` field to `DocumentSummary` and see it appear.
3. Run the same summary with `DOCUMIND_EFFORT=low` vs `high`, then compare quality and `/cost`.
4. Remove the few-shot example from `build_summary_messages`. Does the style change?

## Tests

```powershell
uv run python -m pytest tests/test_documind.py -v
```
The tests use a fake client, so they need no API key and cost nothing.

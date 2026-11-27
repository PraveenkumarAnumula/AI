"""Phase 1: a command-line chatbot with streaming replies.

Run it:
    uv run python -m documind.chat

Commands while chatting:
    /cost   show tokens used and estimated cost so far
    /reset  forget the conversation and start fresh
    /exit   quit (or press Ctrl+C)

Concepts: system prompts, message history (multi-turn), streaming,
stop reasons (including refusals), token usage and cost, error handling.
"""

import anthropic
from rich.console import Console

from documind.config import Settings, load_settings
from documind.llm import MissingAPIKeyError, UsageTracker, make_client, request_options
from documind.prompts import CHAT_SYSTEM_PROMPT

console = Console()


class ChatSession:
    """Keeps the conversation history and sends it to Claude on every turn.

    The API is stateless: it doesn't remember earlier messages, so we resend
    the whole conversation each time.
    """

    def __init__(self, client: anthropic.Anthropic, settings: Settings) -> None:
        self.client = client
        self.settings = settings
        self.messages: list[dict] = []
        self.usage = UsageTracker(model=settings.model)

    def reset(self) -> None:
        self.messages.clear()

    def send(self, user_text: str) -> str:
        """Send one message, print the reply as it streams in, and return it."""
        self.messages.append({"role": "user", "content": user_text})

        with self.client.beta.messages.stream(
            **request_options(self.settings),
            system=CHAT_SYSTEM_PROMPT,
            messages=self.messages,
        ) as stream:
            for text in stream.text_stream:  # each piece of text as it arrives
                console.print(text, end="", markup=False, highlight=False)
            final = stream.get_final_message()
        console.print()

        self.usage.add(final.usage)

        if final.stop_reason == "refusal":
            # Don't keep a declined turn in the history; let the user rephrase.
            self.messages.pop()
            console.print(
                "[yellow]The model declined this request. Try rephrasing it.[/]"
            )
            return ""
        if final.stop_reason == "max_tokens":
            console.print(
                "[yellow](Reply was cut off: it hit the max_tokens limit.)[/]"
            )

        # Append the FULL content (not just the text): it can include thinking
        # blocks that the model needs to see again on the next turn.
        self.messages.append({"role": "assistant", "content": final.content})
        return "".join(block.text for block in final.content if block.type == "text")


def main() -> None:
    try:
        settings = load_settings()
        client = make_client()
    except (MissingAPIKeyError, ValueError) as error:
        console.print(f"[red]{error}[/]")
        return

    session = ChatSession(client, settings)
    console.print(
        f"[bold cyan]DocuMind chat[/] (model: {settings.model}, "
        f"effort: {settings.effort})"
    )
    console.print("[dim]Type /cost, /reset or /exit. Ctrl+C also quits.[/]\n")

    while True:
        try:
            user_text = console.input("[bold green]You:[/] ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not user_text:
            continue
        if user_text == "/exit":
            break
        if user_text == "/reset":
            session.reset()
            console.print("[dim]Conversation cleared.[/]\n")
            continue
        if user_text == "/cost":
            console.print(f"[dim]{session.usage.summary()}[/]\n")
            continue

        console.print("[bold magenta]DocuMind:[/] ", end="")
        try:
            session.send(user_text)
        except anthropic.AuthenticationError:
            console.print(
                "\n[red]Your API key was rejected. Check ANTHROPIC_API_KEY in .env.[/]"
            )
            break
        except anthropic.RateLimitError:
            session.messages.pop()
            console.print("\n[yellow]Rate limited. Wait a moment and try again.[/]")
        except anthropic.APIConnectionError:
            session.messages.pop()
            console.print(
                "\n[yellow]Network problem. Check your internet connection.[/]"
            )
        except anthropic.APIStatusError as error:
            session.messages.pop()
            console.print(f"\n[red]API error {error.status_code}: {error.message}[/]")
        console.print()

    console.print(f"\n[dim]Session total: {session.usage.summary()}[/]")


if __name__ == "__main__":
    main()

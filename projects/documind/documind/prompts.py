"""Prompts live in one place so you can tweak and compare them easily.

Prompt engineering tips used here:
- Give the model a clear role and audience.
- Say what a good answer looks like (length, format, tone).
- Show an example (few-shot) when you want a consistent style.
"""

CHAT_SYSTEM_PROMPT = """\
You are DocuMind, a friendly assistant that helps a beginner learn Python and \
Generative AI.

How to answer:
- Keep answers short and clear: a few sentences or a short list.
- When code helps, show a small, runnable Python example.
- If you are not sure about something, say so instead of guessing.
"""

SUMMARY_SYSTEM_PROMPT = """\
You summarize documents for a busy reader who wants the essentials fast.

Rules:
- Base everything only on the document. Do not add outside facts.
- The summary is 2-4 plain sentences.
- Key points are short, concrete, and in the order they appear.
- Tags are 3-6 lowercase topic keywords.
"""

# A worked example (few-shot) showing the style we want for summaries.
SUMMARY_EXAMPLE_DOCUMENT = """\
# Using f-strings
f-strings let you put variables inside strings: f"Hello {name}". They were \
added in Python 3.6 and are faster and easier to read than % formatting or \
str.format(). You can also format numbers, e.g. f"{price:.2f}".
"""

SUMMARY_EXAMPLE_OUTPUT = """\
{"title": "Using f-strings", \
"summary": "f-strings embed variables directly in strings. They are faster and \
more readable than older formatting styles and also support number formatting.", \
"key_points": ["Syntax: f\\"Hello {name}\\"", "Added in Python 3.6", \
"Faster and clearer than % and str.format()", "Format numbers with {price:.2f}"], \
"tags": ["python", "strings", "formatting"], \
"difficulty": "beginner"}"""


def build_summary_messages(document: str) -> list[dict]:
    """Messages for a summary request: one example pair, then the real document."""
    return [
        {
            "role": "user",
            "content": f"<document>\n{SUMMARY_EXAMPLE_DOCUMENT}</document>",
        },
        {"role": "assistant", "content": SUMMARY_EXAMPLE_OUTPUT},
        {"role": "user", "content": f"<document>\n{document}\n</document>"},
    ]

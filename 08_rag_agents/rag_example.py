"""RAG in miniature: find the most relevant document for a question.

Real RAG swaps the word-overlap score for embeddings + a vector DB,
then sends the best documents to an LLM along with the question.
"""

DOCS = [
    "Python lists are ordered and mutable.",
    "Dictionaries map keys to values.",
    "A virtual environment isolates project packages.",
]


def score(question: str, doc: str) -> int:
    """Count shared words: a toy stand-in for embedding similarity."""
    q_words = set(question.lower().split())
    d_words = set(doc.lower().rstrip(".").split())
    return len(q_words & d_words)


def retrieve(question: str, k: int = 1) -> list[str]:
    return sorted(DOCS, key=lambda d: score(question, d), reverse=True)[:k]


def main() -> None:
    question = "what does a virtual environment do"
    print("Q:", question)
    print("Best context:", retrieve(question))


if __name__ == "__main__":
    main()

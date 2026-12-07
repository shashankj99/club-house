"""Coding Club FAQ Assistant workshop CLI."""

import argparse
import json
import math
import sys
from pathlib import Path
from typing import cast


FAQ_PATH = Path(__file__).resolve().parent / "data" / "faq.json"
FAQ_FIELDS = ("id", "title", "answer")
OLLAMA_HOST = "http://127.0.0.1:11434"
EMBEDDING_MODEL = "hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF:Q8_0"
EMBEDDING_DIMENSIONS = 1024
QUERY_INSTRUCTION = (
    "Given a question about a coding club, retrieve FAQ passages that answer the question."
)


# Day 1 exercise: Load the JSON knowledge base and check each entry.
def load_faq(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as faq_file:
        raw_entries: object = json.load(faq_file)

    if not isinstance(raw_entries, list):
        raise ValueError("The FAQ must be a JSON array of entries.")

    entries = cast(list[object], raw_entries)
    faq: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    for position, raw_entry in enumerate(entries, start=1):
        if not isinstance(raw_entry, dict):
            raise ValueError(f"FAQ entry {position} must be a JSON object.")

        # JSON object keys are strings. Values still need to be checked.
        entry = cast(dict[str, object], raw_entry)
        fields: dict[str, str] = {}
        for field in FAQ_FIELDS:
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"FAQ entry {position} needs a nonblank '{field}'.")
            fields[field] = value.strip()

        entry_id = fields["id"]
        if entry_id in seen_ids:
            raise ValueError(f"FAQ entry {position} repeats the ID '{entry_id}'.")
        seen_ids.add(entry_id)
        faq.append(fields)

    return faq


# Day 1 exercise: Print one title per entry in the order it appears in the file.
def print_titles(entries: list[dict[str, str]]) -> None:
    for entry in entries:
        print(entry["title"])


def embed_texts(texts: list[str]) -> list[list[float]]:
    # Import the client here so Day 1 can still run with just Python.
    try:
        from httpx import RequestError
        from ollama import Client, ResponseError
    except ImportError as error:
        raise RuntimeError("Install the client with 'python -m pip install ollama'.") from error

    try:
        client = Client(host=OLLAMA_HOST, timeout=60, trust_env=False, follow_redirects=False)
        with client:
            vectors = client.embed(model=EMBEDDING_MODEL, input=texts).embeddings
    except ConnectionError as error:
        raise RuntimeError("Start Ollama locally and run the comparison again.") from error
    except RequestError as error:
        raise RuntimeError(f"The local Ollama request failed. Check Ollama and retry. {error}") from error
    except ResponseError as error:
        if error.status_code == 404:
            raise RuntimeError(f"Load the model with 'ollama pull {EMBEDDING_MODEL}'.") from error
        raise RuntimeError(f"Ollama could not embed the texts. {error}") from error

    if len(vectors) != len(texts):
        raise RuntimeError("Ollama did not return one embedding per text.")
    for vector in vectors:
        if (
            len(vector) != EMBEDDING_DIMENSIONS
            or not all(map(math.isfinite, vector))
            or not any(vector)
        ):
            raise RuntimeError("Ollama returned an invalid embedding. Check the installed model.")
    return [list(vector) for vector in vectors]


# Day 2 exercise: Compare two embeddings using cosine similarity.
def cosine_similarity(first: list[float], second: list[float]) -> float:
    dot_product = sum(a * b for a, b in zip(first, second, strict=True))
    return dot_product / (math.hypot(*first) * math.hypot(*second))


def compare_passages(question: str) -> None:
    passages = ["Membership is free.", "We meet on Fridays."]
    query = f"Instruct: {QUERY_INSTRUCTION}\nQuery: {question}"
    question_vector, *passage_vectors = embed_texts([query, *passages])

    scores: list[tuple[float, str]] = []
    for passage, vector in zip(passages, passage_vectors, strict=True):
        score = cosine_similarity(question_vector, vector)
        scores.append((score, passage))

    print(f"Question: {question}")
    print(f"Embedding dimensions: {len(question_vector)}")
    print("Cosine similarity (higher means closer):")
    for score, passage in sorted(scores, reverse=True):
        print(f"  {score:.4f}  {passage}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Coding Club FAQ Assistant")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="Check the Day 1 setup.")
    actions.add_argument("--list", action="store_true", help="List the FAQ titles.")
    actions.add_argument(
        "--compare",
        nargs="?",
        const="How much does it cost to join?",
        metavar="QUESTION",
        help="Compare two passages with embeddings. Defaults to a membership fees question.",
    )
    args = parser.parse_args()

    question: str | None = args.compare
    if question is not None:
        question = question.strip()
        if not question:
            parser.error("--compare needs a nonblank question.")
        try:
            compare_passages(question)
        except (RuntimeError, ValueError) as error:
            print(f"Could not compare passages: {error}", file=sys.stderr)
            return 1
        return 0

    if not (args.check or args.list):
        parser.print_help()
        return 0

    try:
        entries = load_faq(FAQ_PATH)
    except (OSError, ValueError) as error:
        print(f"Could not load {FAQ_PATH}: {error}", file=sys.stderr)
        return 1

    if args.check:
        print(f"FAQ: {len(entries)} valid entries")
        print("Day 1 setup check passed.")
    else:
        print_titles(entries)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

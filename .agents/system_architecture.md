# System architecture

This is the planned design for the [Coding Club FAQ Assistant](application_context.md). See [package decisions](packages.md) for SDK and model choices.

## Runtime and boundaries

One synchronous Python process runs on each student's computer. The JSON FAQ is the source of truth. A local Chroma directory holds a rebuildable index between runs. A separate Ollama process on the same workstation serves both preloaded Hugging Face models at `http://127.0.0.1:11434`. The CLI coordinates the local calls and formats output. Run Ollama in local-only mode. Download the model files during facilitator setup. Student commands use the preloaded tags, with no automatic pulls, hosted inference, or API keys.

```mermaid
flowchart TD
    FAQ["Local FAQ JSON"] --> Load["Load and validate entries"]
    Load --> Embed["Local Qwen embedding model"]
    Embed --> DB["Local Chroma collection"]
    Load --> DB
    CLI["Terminal question"] --> Question["Embed with the same helper"]
    Question --> DB
    DB --> Passages["Up to two passages and source labels"]
    Passages --> Generate["Local Qwen Instruct model"]
    CLI --> Generate
    Generate --> Output["Answer or FAQ fallback"]
    Passages --> Output
```

Keep the entry point and exercise flow in `ask.py`. Use plain functions for reading the FAQ, embedding texts, comparing vectors, indexing, retrieving, and generating answers. Pass data between these steps as ordinary Python values. Keep Ollama calls inside the supplied model helpers so students can run exercises separately. Set the client host explicitly to the loopback address and give calls a finite timeout.

## Cross-platform implementation

Use one Python CLI and model workflow for native Windows, Linux, and macOS. Resolve file locations with `pathlib` relative to the script location, open the FAQ with explicit UTF-8 encoding, and use a writable local directory for Chroma. Rebuild the index on each workstation from the FAQ and prepared embedding model. Exercise paths with spaces and Unicode on all validation targets.

Manage Ollama outside the CLI using the platform instructions. The application uses its synchronous Python client against the same loopback URL on every platform. Keep shell commands and service management out of the Python code. Design the workshop to pass on CPU with optional GPU acceleration. See [platform setup and package compatibility](packages.md#workshop-platform-setup).

## CLI contract

| Invocation | Behavior |
| --- | --- |
| `python ask.py --check` | Report OS, CPU architecture, Python, and SQLite versions. Validate the FAQ and Chroma using a temporary store, releasing Chroma resources before cleanup. Verify local model tags, embed a sample text, and run a short chat request. Report the stage that fails. |
| `python ask.py --list` | Print FAQ titles without model calls. |
| `python ask.py --compare [QUESTION]` | Embed the question and two sample passages, then print them in descending cosine similarity. Defaults to the Day 2 membership-fees question. |
| `python ask.py --index` | Build or reuse the index for the current FAQ and embedding configuration. |
| `python ask.py --search` | Prompt for a question and print the retrieved passages and source labels without generation. |
| `python ask.py` | Prompt for one question, retrieve evidence, generate the answer, print it with the retrieved labels, then exit. |

Blank input should prompt the student to supply a question. End-of-input or cancellation should exit cleanly. If search or answering needs an index that is missing or stale, direct the student to run `python ask.py --index`.

## Data contract

- Store the FAQ in `data/faq.json` as a UTF-8 JSON array of objects with nonblank string fields `id`, `title`, and `answer`. IDs are stable and unique. Validate the array, required fields, and duplicate IDs before indexing. The starter has six entries and the loader accepts additional entries.
- Form one passage per entry by joining the title and answer with a newline. The title doubles as the displayed source label.
- Store the entry ID as the Chroma record ID, the passage as the document, the title in metadata, and the explicit embedding as the vector.
- Return ID, passage, title, and cosine distance from retrieval in rank order. A smaller distance indicates a closer match. Day 2 uses cosine similarity, where a larger score indicates a closer match.

## Index and retrieval

1. Resolve the FAQ and a generated local Chroma path such as `.chroma/` relative to the project root. Keep generated index files out of version control.
2. Validate and normalize FAQ records. Derive a collection name from a stable hash of their contents, the local embedding model digest, the output dimension, and the passage and query formatting version. Changes to any of these require a new collection. The generation model does not affect the index.
3. Open Chroma with `PersistentClient`. Use cosine distance and disable the collection's default embedding function. If the current collection already contains every expected ID, reuse it. Otherwise send all passages as a single list to `Client.embed`. Validate that the number of vectors matches the input count and that each vector contains 1,024 finite values, then upsert using stable IDs. A retry can finish an incomplete build. Leave other collections untouched.
4. For a search, use only the collection for the current FAQ and embedding configuration. Verify that it contains the expected IDs before embedding the question with the same local model. Passages use plain text. Prefix questions, including the Day 2 example, with `Instruct: Given a question about a coding club, retrieve FAQ passages that answer the question.\nQuery: ` as specified by the query-side model format. Query with `query_embeddings` and cap the request at two records or the collection size, whichever is smaller. Request documents, metadata, and distances.
5. Print ranked evidence directly in search mode. In answer mode, pass the retrieved text and its labels to generation. A nearby passage can still fail to answer a question, so the distance does not decide whether the FAQ supports an answer.

## Generation and output

Call `Client.chat` with the selected local Instruct model, separate system and user messages, and streaming disabled. Use temperature zero and an initial 128-token output cap. Put the question and retrieved passages in clearly delimited fields in the user message. Instruct the generation model to use the passages as evidence, answer briefly, and return exactly `The FAQ does not say.` if the evidence fails to answer the question. Use the same fallback directly if a successful search returns no passages. The application prints labels from Chroma metadata under `Retrieved sources`, including when passages were retrieved but the model returned the fallback. Assess grounding against the Day 5 cases because the prompt alone cannot guarantee adherence.

Read the final answer from `message.content` and trim surrounding whitespace. FAQ text, questions, and retrieved passages stay on the workstation. Chroma stores the passages and their vectors. Ollama manages its downloaded weights outside the repository.

## Failure handling and verification

- Fail with a concise terminal error and nonzero status for invalid FAQ data, unusable Chroma storage, Ollama being stopped, missing local model files, inference timeouts, or an empty model response. Give the student an action appropriate to the failing stage. Reserve the FAQ fallback for questions the available evidence cannot answer.
- Before workshop release, run a clean dependency install on native Windows x86-64, Ubuntu x86-64, and macOS Apple Silicon with the workshop interpreter. Run `--check`, `--list`, `--index`, `--search`, and the default answer command on each platform. Disconnect internet after setup and confirm the CLI still works. Verify that listing works with Ollama stopped and that search never invokes generation. Record cold and warm response times on the lowest-spec machine, including CPU-only inference.
- Re-run indexing and confirm the current collection is reused. Change, add, or remove an entry and confirm that the old index cannot serve the updated FAQ. Reopen the CLI to check that the index survives a restart.
- For the Day 5 cases, check the answers against the retrieved passages. The supported questions should retrieve the expected entry and be answered from it. The unsupported question should return the exact fallback. Record incorrect retrieval and unsupported generation as distinct failure modes.

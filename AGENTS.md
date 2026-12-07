# Club House Demo

Build a beginner-friendly Python CLI for the five-day Coding Club FAQ Assistant workshop. Keep FAQ loading, embedding, retrieval, and answer generation visible as separate steps students can inspect.

- [Application context](.agents/application_context.md) covers scope, exercises, and acceptance criteria.
- [Packages](.agents/packages.md) records dependency choices, rationale, and setup checks. Read it before choosing or adding dependencies.
- [System architecture](.agents/system_architecture.md) defines the data, CLI, indexing, retrieval, and generation contracts.
- [Workshop proposal](docs/Introduction%20to%20Generative%20AI%20Workshop%20Proposal.pdf) is the source for workshop requirements.

Keep answers grounded in the FAQ, show the retrieved source labels, and use `The FAQ does not say.` when the passages cannot answer the question. Run both Hugging Face models locally through Ollama with zero API spend. Build and verify the same CLI on Windows, Linux, and macOS.

Implement only what the current workshop exercise needs. Before finishing a Python change, verify zero strict diagnostics with `pyright --project .` or the Pylance Problems panel using the repository's `pyrightconfig.json`.

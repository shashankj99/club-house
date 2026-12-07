# Coding Club FAQ Assistant

## Day 1 · Load the knowledge base

Use Python 3.12 or later. Day 1 runs offline with Python's standard library.

### Set up the virtual environment

Create and activate `venv` from the project root. If it already exists, run only the activation command.

On macOS or Linux:

```sh
python3 -m venv venv
source venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Run Day 1

With `venv` active, use the same commands on every platform:

```sh
python ask.py --check
python ask.py --list
```

The check loads and validates [the FAQ file](data/faq.json). The list command prints the six titles in file order. When later exercises need packages, install them with `python -m pip` in this same environment.

### Exercise

1. Open [ask.py](ask.py) and find the two marked Day 1 sections. Try writing the JSON load and the title loop yourself, using the provided functions to check your work.
2. Add one fictional entry to the JSON array. Give it a unique `id`, a `title`, and a short `answer`. Add a comma between objects and save the file.
3. Run the list command again. Confirm that your title appears and that the setup check now reports seven valid entries.

## Day 2 · Compare text embeddings

An embedding represents a piece of text as a vector, or list of numbers. Cosine similarity compares the direction of two vectors. A higher score means the model considers the texts a closer match for this task.

### Set up the local embedding model

Install and start Ollama in local-only mode. If the facilitator has already prepared your computer, use the existing installation and model. [Ollama download](https://ollama.com/download) · [Windows, Linux, and macOS setup](.agents/packages.md#workshop-platform-setup)

On macOS, open Ollama from Applications before running the comparison. Keep Ollama running while you work.

With the same `venv` active, run these one-time setup commands from the project folder.

```sh
python -m pip install ollama
ollama pull hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF:Q8_0
```

The model download is about 639 MB. Once the client and model are installed, the exercise runs offline through Ollama on your computer, with no API key or per-call fees. [Qwen model files](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/tree/main)

### Run the comparison

```sh
python ask.py --compare
python ask.py --compare "Do I have to pay to become a member?"
```

The first command asks “How much does it cost to join?” The second rephrases the question. For each run, Qwen embeds the question and the two sample passages. The program prints the embedding size and ranks the passages by cosine similarity. Check whether “Membership is free.” scores higher than “We meet on Fridays.” in both runs.

### Exercise

1. Find `cosine_similarity` in [ask.py](ask.py). Pair up the numbers in both vectors, multiply each pair, and add the products to get the dot product. Divide by the product of the two vector lengths.
2. Predict which passage will rank first for a question about meeting days. Check your prediction with `python ask.py --compare "What day are club meetings?"`.
3. Compare the scores across the three runs. Describe what happens to the ranking when the wording changes and when the topic changes.

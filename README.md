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

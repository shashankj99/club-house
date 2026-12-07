# Day 1 Student Notes for the Coding Club FAQ Assistant

Today you read the coding club's knowledge base from a JSON file, check that its entries are usable, and print their titles in the terminal. By the end of the exercise, you can add a new club fact and see its title on the next run. Work with these two files open. [Python script](../ask.py) · [FAQ data](../data/faq.json)

## The knowledge base

A **knowledge base** is a collection of information an application can use. Our knowledge base is a frequently asked questions (FAQ) file for a fictional coding club. Each entry covers one topic, such as membership fees or meeting times. Later in the workshop, each entry will serve as one passage the assistant can retrieve when answering a question.

**JSON** is a text format for storing structured data. In `faq.json`, square brackets surround the whole array, and curly braces surround each entry. After Python reads the file, the JSON array becomes a Python **list** and each JSON object becomes a **dictionary**. A dictionary stores values under named keys. For example, `entry["title"]` gets the text stored under the `title` key.

Here is one entry from the file.

```json
{
  "id": "membership-fees",
  "title": "Membership fees",
  "answer": "Membership is free. There is no fee to join or attend regular meetings."
}
```

| Field | Purpose |
| --- | --- |
| `id` | A unique name for the entry. Give each new entry an ID of its own. |
| `title` | A short label that explains the topic. This is what the list command prints. |
| `answer` | The club information the assistant can use later. Day 1 checks that this field contains text. |

Double quotes mark the keys and string values. A colon joins a key to its value. Commas separate fields inside an object and objects inside the array. The last field or object has no trailing comma.

## Run the Day 1 application

Create and activate `venv` using the setup instructions, then work from the project folder. An activated virtual environment lets `python` run the interpreter in that environment. Day 1 uses Python's standard library and runs offline. [Virtual environment setup](../README.md#set-up-the-virtual-environment)

```sh
python ask.py --check
python ask.py --list
```

`--check` reads and validates the FAQ. With the original data, it prints the following.

```text
FAQ: 6 valid entries
Day 1 setup check passed.
```

`--list` reads and validates the same file, then prints each title in file order.

```text
Joining the club
Meeting times
Equipment and laptops
Membership fees
Missed meetings
Contacting the club
```

Running `python ask.py` by itself displays help. Use one flag per run. Both `--check` and `--list` read the current file, so your saved edits take effect the next time you run either command.

## Read the Python code line by line

Use the line numbers to follow the current [ask.py](../ask.py). Blank lines separate related parts. Indentation shows which statements belong inside a function, loop, or condition.

### Imports and constants

| Line | What it means |
| --- | --- |
| 1 | The triple-quoted text is the module docstring. It describes the purpose of the file. |
| 3 | `import argparse` brings in Python's tools for command-line flags and help text. |
| 4 | `import json` brings in the reader that converts JSON text into Python values. |
| 5 | `import sys` gives the script access to `sys.stderr`, the terminal's error output stream. |
| 6 | `from pathlib import Path` imports a class for building and opening file paths on different operating systems. |
| 7 | `from typing import cast` imports a way to tell a type checker what to expect from a value. |
| 10 | `__file__` identifies the script. `Path(__file__).resolve().parent` finds its folder. The `/` operators join folder and file names to locate `data/faq.json` beside the script's project files. |
| 11 | `FAQ_FIELDS` is a tuple containing the three required keys. The loader uses it to check each field in the same order. |

### Read the file and check the list

| Line | What it means |
| --- | --- |
| 14 | The comment marks the loading exercise. Python skips comments. |
| 15 | `def load_faq(...)` defines the function. The argument annotation says it takes a `Path`. The return annotation says it gives back a list of dictionaries with string keys and string values. |
| 16 | `path.open(encoding="utf-8")` opens the file as UTF-8 text. The `with` block gives the open file the name `faq_file` and closes it when the block finishes. |
| 17 | `json.load(faq_file)` reads and parses the JSON. The `object` annotation reflects that the program still needs to check what kind of value it read. |
| 19 | `isinstance(raw_entries, list)` checks the outer structure. The `not` makes this branch run when the file contains something other than a list. |
| 20 | `raise ValueError(...)` stops loading and sends an explanation back to the command that called the function. |
| 22 | The program already confirmed it has a list. `cast(list[object], raw_entries)` tells the type checker that the items should be treated as unchecked objects. A cast leaves the runtime value as it is. |
| 23 | `faq` starts as an empty list. It collects the entries that pass validation. |
| 24 | `seen_ids` starts as an empty set of strings. A set lets the code check whether it has seen an ID before. |

### Check each entry and return the FAQ

| Line | What it means |
| --- | --- |
| 25 | The `for` loop visits each entry. `enumerate(..., start=1)` provides its position starting at one, which makes error messages easier to match to the file. |
| 26 | This `isinstance` check looks for a dictionary, the Python form of a JSON object. |
| 27 | If the entry has the wrong shape, this line raises an error. The `f` before the quotes creates an f-string, which inserts the entry's position where `{position}` appears. |
| 29 | The comment explains why the code can expect string keys and still needs to inspect the values. |
| 30 | The cast describes the checked dictionary to the type checker. Its keys are strings and its values still have the general type `object`. |
| 31 | `fields` is an empty dictionary for the three validated string fields in this entry. |
| 32 | The inner `for` loop visits `id`, `title`, and `answer` in `FAQ_FIELDS`. |
| 33 | `entry.get(field)` reads the named field. A missing key gives `None`, which the next line catches. |
| 34 | This condition catches a value that isn't a string or that becomes empty after `.strip()` removes whitespace from its ends. Python stops evaluating `or` once the first part is true, so `.strip()` is called only on strings here. |
| 35 | The error names the entry and field to fix. |
| 36 | This line stores the trimmed string in `fields` under its original key. |
| 38 | `fields["id"]` retrieves the validated ID for this entry. |
| 39 | `entry_id in seen_ids` checks whether an earlier entry used the same ID. |
| 40 | A repeat raises an error naming the duplicate ID and the later entry's position. |
| 41 | The set records the ID so later entries can be checked against it. |
| 42 | `append` adds this entry to the end of the validated FAQ list, preserving file order. |
| 44 | `return faq` hands the validated list back to the caller after the loop finishes. |

### Print the titles

| Line | What it means |
| --- | --- |
| 47 | The comment marks the part of the exercise that displays the titles. |
| 48 | `print_titles` takes the validated list. `-> None` means the function has no return value for the caller to use. |
| 49 | The loop visits one entry at a time in list order. |
| 50 | Dictionary lookup selects the `title` value. `print` displays it on its own line. |

### Handle the terminal command

| Line | What it means |
| --- | --- |
| 53 | `main` defines the steps for one run of the app. It returns an integer exit status. |
| 54 | The argument parser uses the application name in its help text. |
| 55 | A mutually exclusive group allows at most one of the two flags at a time. |
| 56 | This line defines `--check`. `action="store_true"` gives `args.check` the value `True` when you pass that flag. |
| 57 | This line defines `--list` the same way and supplies its help text. |
| 58 | `parse_args()` reads the command-line arguments and stores the results in `args`. |
| 60 | The condition is true when both flags are absent. |
| 61 | The parser displays the available options. |
| 62 | `return 0` ends the help-only run successfully. |
| 64 | The `try` block marks the operation whose expected errors the app will handle. |
| 65 | The app calls `load_faq` with the path to the project's JSON file. |
| 66 | `except` catches file access errors such as a missing file and value errors such as invalid JSON or invalid entries. `as error` gives the error a name. |
| 67 | The f-string inserts the file path and the explanation. `file=sys.stderr` sends it to the error output stream. |
| 68 | `return 1` signals that the run failed. |
| 70 | With valid data, this condition chooses what to display. |
| 71 | `len(entries)` counts the entries. The f-string inserts the count in the setup result. |
| 72 | This line confirms that the Day 1 setup check passed. |
| 73 | `else` runs for `--list` because the earlier help branch already handled a run with neither flag. |
| 74 | The app calls `print_titles` with the validated entries. |
| 75 | `return 0` signals that the chosen command succeeded. |
| 78 | Python sets `__name__` to `"__main__"` when you run `ask.py` directly. Importing the file lets you reuse its functions without starting the CLI. |
| 79 | `main()` returns the status. `SystemExit` passes it to the terminal when the program ends. |

## Add a seventh entry

1. Open `data/faq.json`. Add a comma after the final `}` and put the following example before the closing `]`, or write one of your own.

   ```json
   {
     "id": "project-showcase",
     "title": "Project showcase",
     "answer": "Members can share a short demo at the final meeting of the month."
   }
   ```

2. Save the file and run `python ask.py --list`. The new title should appear on the last line.
3. Run `python ask.py --check`. It should report `FAQ: 7 valid entries`.

If the terminal reports a JSON error, look at the line and column in the message and check the surrounding commas, quotes, and brackets. If it reports a missing field or duplicate ID, find the numbered entry in the array and correct that entry. The app finishes validation before it prints any titles.

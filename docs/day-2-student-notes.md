# Day 2 Student Notes for the Coding Club FAQ Assistant

Today you turn a question and two sample passages into **embeddings**, compare them with **cosine similarity**, and rank the passages. You will see what happens when a student rephrases a question and when they ask about a different topic. [Python script](../ask.py) · [Day 2 setup](../README.md#day-2--compare-text-embeddings)

## How a program compares the meaning of text

On Day 1, Python read and displayed text from the FAQ file. Today you ask which of two sentences is closer in meaning to a question. A search for shared words could miss the connection between “How much does it cost to join?” and “Membership is free.” The question uses `cost` and `join`, while the passage uses `membership` and `free`.

An **embedding** represents a piece of text as a **vector**, which you can picture as a list of numbers. Each position in that list is a dimension. The local Qwen model gives this exercise 1,024 numbers for each text. The program compares each question vector with the passage vectors from the same model. The pattern across the numbers helps the model represent meaning.

Qwen is the model that produces the vectors. Ollama runs it on your computer, and the Python client passes the texts to Ollama at `127.0.0.1`. This address points back to your own computer. After the one-time setup, the exercise can run offline with no API key. The code adds a short task instruction to the question so the model knows it is looking for a coding-club FAQ passage. It sends the two passages as plain text.

### Cosine similarity

Think of a vector as an arrow with a direction and a length. Cosine similarity measures how closely two arrows point in the same direction. It is the **dot product** divided by the product of the two vector lengths.

For a small example, compare `[3, 4]` with `[0, 5]`.

1. Multiply numbers in matching positions and add the products. The dot product is `(3 × 0) + (4 × 5) = 20`.
2. Find each vector's length. The first is `√(3² + 4²) = 5`. The second is `√(0² + 5²) = 5`.
3. Divide the dot product by the product of the lengths. The cosine similarity is `20 / (5 × 5) = 0.8`.

A score of `1` means the vectors point in the same direction, `0` means they are perpendicular, and `-1` means they point in opposite directions. Use the higher score to pick the closer passage, then read the passage to see whether it answers the question.

## Run the Day 2 application

Activate your existing `venv` and keep Ollama running. On macOS, open Ollama from Applications. If you still need the Python client or model, follow the one-time setup in the README. [Day 2 setup](../README.md#set-up-the-local-embedding-model)

```sh
python ask.py --compare
python ask.py --compare "Do I have to pay to become a member?"
python ask.py --compare "What day are club meetings?"
```

When you omit the question after `--compare`, the app uses “How much does it cost to join?” Here is an example from a local run.

```text
Question: How much does it cost to join?
Embedding dimensions: 1024
Cosine similarity (higher means closer):
  0.6518  Membership is free.
  0.3879  We meet on Fridays.
```

The two fees questions put “Membership is free.” first. The meeting-day question puts “We meet on Fridays.” first. The scores can differ even when the top passage stays the same. Today the app compares two fixed passages written in the script and displays the ranking. `--list` and `--check` still read the JSON file. Try each action in its own command.

## Read the Day 2 code line by line

These line numbers refer to `ask.py` at the end of Day 2. Follow the function names if you are reading a later version of the file. The tables cover the new code and the changes to how the terminal command is handled. [Python script](../ask.py)

### Imports and settings

| Line | What it means |
| --- | --- |
| 5 | `import math` gives the script access to `math.hypot` for vector lengths and `math.isfinite` for checking the returned numbers. |
| 13 | `OLLAMA_HOST` gives the Python client the local address and port of the Ollama server. |
| 14 | `EMBEDDING_MODEL` names the exact Qwen model that Ollama should load. `Q8_0` selects the downloaded version of the model weights. |
| 15 | `EMBEDDING_DIMENSIONS` records how many numbers the program expects in each vector. |
| 16–18 | The parentheses let the assignment span multiple lines. The string inside tells Qwen to look for coding-club FAQ passages that answer the question. |

### Get the vectors with `embed_texts`

| Line | What it means |
| --- | --- |
| 60 | The function accepts a list of text strings. It returns a list containing one list of decimal numbers for each string. |
| 61 | The comment explains why the imports are inside this function. They run only when the app needs embeddings, so Day 1 commands can run with just Python. |
| 62 | `try` starts a block that can fail if a package is missing. |
| 63 | `RequestError` lets the app catch failures while sending the HTTP request, such as a timeout. The Ollama Python package installs `httpx` as a dependency. |
| 64 | `Client` sends requests to Ollama. `ResponseError` represents an error reported by the Ollama server. |
| 65 | `except ImportError as error` catches a failed import and gives the original error a name. |
| 66 | The function raises a `RuntimeError` with the installation command. `from error` preserves the original cause. |
| 68 | A second `try` block handles failures during the connection and model request. |
| 69 | The client uses the local address and a 60-second HTTP timeout. `trust_env=False` ignores proxy settings inherited from the environment. `follow_redirects=False` stops the client from following redirects to another address. |
| 70 | `with client` ensures that Python closes the client when the block ends, including when a request fails. |
| 71 | `client.embed` sends the model name and the whole list of texts in one call. `.embeddings` takes the vectors from the response, in input order. |
| 72 | `except ConnectionError` handles the case where the client cannot connect to Ollama. |
| 73 | The error tells the student to start Ollama and retry. |
| 74 | This branch catches other request failures represented by `RequestError`. |
| 75 | The error tells the student to check Ollama and includes the original request message. |
| 76 | This branch handles an error response sent by Ollama. |
| 77 | The code checks for status `404`, which this exercise handles as a missing model. |
| 78 | The f-string puts the configured model name into the download command. |
| 79 | Other responses from Ollama are shown with a message explaining which step failed. |
| 81 | This check compares the number of returned vectors with the number of input texts. |
| 82 | A mismatch stops the comparison since the app needs one vector for every text. |
| 83 | The `for` loop checks one returned vector at a time. |
| 84–88 | The multi-line `if` rejects a vector with the wrong size, a non-finite number, or only zeros. `map(math.isfinite, vector)` checks each number, `all` requires every check to pass, and `any(vector)` looks for at least one nonzero number. An all-zero vector would have length zero and make the cosine calculation divide by zero. |
| 89 | This error prompts the student to check the installed model if any vector fails validation. |
| 90 | The list comprehension converts each returned vector to a plain Python list and gathers them in order. |

### Score and rank the passages

| Line | What it means |
| --- | --- |
| 93 | The comment marks the cosine similarity exercise. |
| 94 | `cosine_similarity` takes two lists of numbers and returns a `float` score. |
| 95 | `zip` pairs values at the same positions, and `strict=True` requires equal lengths. Each pair is multiplied as `a * b`. `sum` adds those products to get the dot product. |
| 96 | `*first` and `*second` unpack each list so `math.hypot` receives its numbers individually and computes the vector's length. The expression divides the dot product by the product of those lengths. |
| 99 | `compare_passages` takes the question as a string. Its `None` return annotation indicates that the function displays its result directly. |
| 100 | The list holds the two fixed passages for the demonstration. |
| 101 | The f-string constructs the text Qwen will embed for the question. `\n` starts a new line between the task instruction and the question. |
| 102 | `[query, *passages]` builds a list with the question text followed by both passages. On the left of `=`, the first vector goes into `question_vector`, and `*passage_vectors` collects the rest. |
| 104 | `scores` starts empty. It will hold pairs with a number first and a passage string second. |
| 105 | `zip` pairs each original passage string with its returned vector. `strict=True` checks that the two lists have the same number of items. |
| 106 | The function compares the question vector with the current passage vector. |
| 107 | `append` saves the score together with the passage it belongs to. |
| 109 | The output starts with the question as the student entered it, after trimming spaces at the ends. |
| 110 | `len(question_vector)` counts the numbers in the question vector. |
| 111 | This heading tells the student how to read the scores. |
| 112 | `sorted` orders the pairs by their first item, the score. `reverse=True` puts the highest scores first. The loop unpacks each pair into `score` and `passage`. |
| 113 | `:.4f` displays the score to four decimal places. Sorting uses the scores before this formatting step. |

### Handle `--compare` in `main`

| Line | What it means |
| --- | --- |
| 118 | The existing mutually exclusive group now includes `--compare`, so you can choose at most one action per run. |
| 121–122 | `actions.add_argument` registers the new `--compare` option. |
| 123 | `nargs="?"` allows zero or one value after `--compare`. Quotes keep a multiword question together as a single value in the terminal. |
| 124 | `const` supplies the default fees question when you pass `--compare` by itself. |
| 125–127 | `metavar` gives the optional value the label `QUESTION` in the help output. `help` describes the option, and the closing parenthesis ends the function call. |
| 128 | `parse_args()` reads the flags and any supplied question. |
| 130 | `args.compare` contains the supplied question, the default fees question, or `None` when the flag is absent. `str \| None` describes those possible types. |
| 131 | The new branch runs only when `--compare` was supplied. |
| 132 | `.strip()` removes whitespace from the beginning and end of the question. |
| 133–134 | If the string is now empty, `parser.error` prints a usage message and exits with status `2`. |
| 135–136 | The `try` block runs the comparison so the command can handle expected failures. |
| 137–139 | The handler prints runtime and value errors to `sys.stderr`, the terminal's error stream, then returns status `1`. |
| 140 | A successful comparison returns status `0` and ends before the code that loads the Day 1 FAQ file. |

## Practice and check your understanding

1. Write a different question about when the club meets. Predict which passage will rank first, then run the command to check.
2. Rephrase the fees question in your own words. Record both scores and check whether the same passage ranks first.
3. Work out the cosine similarity of `[1, 0]` and `[0, 1]` on paper. Follow lines 95–96 and identify which part of the calculation makes the score zero.

If the app asks you to start Ollama, open it and retry. If it asks you to load the model, run the `ollama pull` command shown in the error once. If the Python client is missing, use `python -m pip install ollama` inside the active `venv`.

# Application context

[Workshop proposal](../docs/Introduction%20to%20Generative%20AI%20Workshop%20Proposal.pdf) (pp. 2–4) defines the teaching goals, exercises, and final deliverable. [System architecture](system_architecture.md) records the implementation decisions for the workshop.

## Product scope

The Coding Club FAQ Assistant is a Python terminal application for students who know variables, functions, and how to run a script. Each student works with a local project and an instructor-supplied starter script with marked exercise sections. The facilitator supplies setup instructions, sample data, model helpers, and preloaded Hugging Face models through local Ollama. The host supplies computers with Python and an editor, internet access for initial setup, and a projector. Support the same exercises on Windows, Linux, and macOS, with offline operation after setup and zero API spend. See [package and model decisions](packages.md#workshop-platform-setup) for platform-specific setup.

The starter knowledge base contains six short fictional entries covering joining, meeting times, equipment, membership fees, missed meetings, and contact information. Each entry is one passage. The JSON remains readable and editable so students can inspect the entire knowledge base and add an entry on Day 1.

A student runs `python ask.py`, enters one question, and sees a short answer followed by the titles of the retrieved entries. The title serves as the source label, so the starter data needs only `id`, `title`, and `answer`. For the proposal's fees example, the answer is that membership is free and `Membership fees` appears among the retrieved labels. For a question about certificates, which the starter FAQ does not cover, the expected answer is exactly `The FAQ does not say.`

The workshop scope ends at the local CLI, JSON FAQ, and persistent Chroma index. Longer documents and improved retrieval belong to the Day 5 discussion.

## Workshop milestones

| Day | Exercise | End-of-day result |
| --- | --- | --- |
| 1 | Run the setup check, load the FAQ, print its titles, add a fictional entry, and rerun. | The project displays the supplied and newly added entries. |
| 2 | Embed a fees question, “Membership is free,” and “We meet on Fridays.” Compare the scores and repeat with a rephrased question. | Students can see a relevant passage rank above an unrelated one. |
| 3 | Index the FAQ in local Chroma. Query “Should I bring my own computer?” and another question and inspect both returned passages. | Terminal search returns the two nearest entries with text and source labels. |
| 4 | Connect search to the generation helper. Write the grounding and fallback instructions and try a covered and an uncovered question. | The CLI displays a grounded answer or the fallback, with retrieved source labels. |
| 5 | Run one question close to the FAQ wording, one rephrased question, and one unsupported question. Demonstrate a correct answer and the fallback. | Students can compare responses to the retrieved evidence and explain whether a wrong result came from retrieval or generation. |

## Completion criteria

- Provide a runnable CLI, a small FAQ JSON file, run instructions, and three recorded test results.
- Record the question, retrieved labels and passages, expected outcome, actual response, and any retrieval or generation error for each of the three cases.
- Show the evidence even when the model returns the fallback. Label it as retrieved material so students can inspect what the model received.
- Keep the search step runnable on its own so a student can diagnose a retrieval problem before investigating the generated answer.

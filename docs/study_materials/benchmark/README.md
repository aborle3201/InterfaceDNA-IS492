# Track B benchmark: LLM alone vs LLM + rules

This benchmark asks one question: **is an academic answer more accurate when an LLM is combined with InterfaceDNA's deterministic rules than when the LLM answers by itself?**

It also includes an ablation. One condition gives the LLM the exact source text it needs (like a perfect retrieval step). Another runs the rules with the correct task supplied, which separates errors made by the LLM's understanding step from errors made by the rules.

## Files

| File | What it is |
|---|---|
| `benchmark.py` | One script that builds the questions, runs every condition and analyses the results. It uses Python and the app's own code only. |
| `questions.json` | 36 questions, each with a gold answer, the source of that answer, the correct intent and the source text given in the "LLM + source text" condition. |
| `results/<condition>.jsonl` | Every answer, with latency and token counts. One line per question. |
| `results/summary.json` | Accuracy, wrong-answer rate, no-answer rate, latency, tokens and cost for each condition, plus accuracy by question type. |
| `results/errors.csv` | Every answer that wasn't correct, used for the error analysis. |
| `RESULTS.md` | The results and what they show. |
| `../../figures/benchmark_*.svg` | Charts: outcome by condition, accuracy by question type, latency and cost. |

## Questions (36)

| Type | n | Example | Gold answer comes from |
|---|---|---|---|
| clash | 6 | "Do IS 142 and IS 413 have a time clash in Spring 2027?" | Course Explorer section times. Only courses that can be taken exactly one way are used, so the answer is unambiguous. |
| prereq | 4 | "Do my completed or current courses meet the prerequisites for CS 211?" | Catalog prerequisite (single course) checked against the synthetic record |
| overlap | 4 | "Can I earn credit for both CS 210 and CS 211?" | Course Explorer "Credit is not given for both" sentence, plus one unrelated control pair |
| offered | 4 | "Is CS 400 offered in Spring 2027?" | Course Explorer Spring 2027 sections |
| deadline | 4 | "Last day to drop a full-semester course with a tuition refund in Spring 2027?" | Quoted Registrar calendars |
| fulltime | 2 | "As an F-1 student, what is my minimum number of credit hours?" (one undergraduate, one graduate) | ISSS full-time rule |
| holds | 4 | "How many registration holds are on my account?" | Synthetic record |
| hours | 4 | "How many credit hours am I registered for in Spring 2027?" | Synthetic record |
| degree | 4 | "Does CS 425 count toward my degree requirements?" | Program requirements in the Academic Catalog |

`build` computes the gold answers directly from the raw sources. It uses code separate from `app/planner.py` and `app/rules.py`.

## Conditions

All conditions use the same questions, the same synthetic student and the same model: `openai/gpt-oss-120b` on Groq, temperature 0.

| Condition | What the system gets |
|---|---|
| **LLM only** | The question and the student's full record (program, visa, holds, every course with term, status, grade and credits). This is the same situation as a student pasting their record into a chatbot such as ChatGPT. |
| **LLM + source text** | The same, plus the exact source text needed (section times, the catalog sentence, the calendar quote). This is an upper bound for retrieval-augmented generation, because retrieval here is perfect. |
| **InterfaceDNA, prompt v1** | The full app pipeline with the prompt as it was before this benchmark (`prompts/system_v1.txt`): the LLM extracts the intent and details, the server validates them, and the rules answer. |
| **InterfaceDNA, prompt v2** | The same pipeline with the current app prompt (`app/prompts/system.txt`). It adds two few-shot examples, for credit overlap and prerequisites, using courses that aren't in the benchmark. This is the prompt-variant ablation. |
| **Rules, gold intent** | The rules with the correct intent and details supplied, and no LLM. It shows how much of the pipeline's error comes from the understanding step. |

## Scoring

- **Correct:** the answer matches the gold answer.
- **Wrong:** a definite answer that doesn't match. This counts as a confident error or made-up fact.
- **No answer:** the LLM returned null or said it was unsure, or the rules didn't state the answer.

Latency is wall-clock time per question, including the model call. Cost uses Groq's list price for `openai/gpt-oss-120b`: $0.33 per 1M input tokens and $0.71 per 1M output tokens, from console.groq.com/docs/models, retrieved 2026-12-03.

## How to rerun

From the repository root, with `GROQ_API_KEY` in `app/.env`:

```bash
app/.venv/bin/python docs/study_materials/benchmark/benchmark.py build     # optional: regenerate questions.json
app/.venv/bin/python docs/study_materials/benchmark/benchmark.py run       # all conditions (about 30 min on the free tier)
app/.venv/bin/python docs/study_materials/benchmark/benchmark.py analyze   # summary, errors.csv and charts
```

`run` skips questions that already have a cached answer. Delete `results/<condition>.jsonl` to rerun a condition.

## Limitations

- **Small set:** 36 questions and one run per condition. The model is non-deterministic even at temperature 0, so small differences shouldn't be over-read.
- **ChatGPT isn't called directly.** "LLM only" uses the same open-weight model the app uses, so the comparison isolates the effect of the rules rather than a difference in models.
- **The rules condition reads the same sources the gold answers come from.** Its high score shows that the pipeline is wired correctly and reads the sources faithfully. It doesn't show that the sources themselves are complete or correct.
- **Narrow question types:** the questions are factual and checkable on purpose. Open-ended advising quality is covered by the user study, not this benchmark.

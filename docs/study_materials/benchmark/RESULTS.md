# Benchmark results (December 3, 2026)

36 questions, 5 conditions, model `openai/gpt-oss-120b` on Groq at temperature 0, one run per condition. Raw answers are in `results/*.jsonl`, totals in `results/summary.json` and every miss in `results/errors.csv`. The method is described in `README.md`.

## Overall

| Condition | Correct | Wrong (stated confidently) | No answer | Median latency | Cost per 100 questions |
|---|---|---|---|---|---|
| LLM only (record pasted in, like a chatbot) | 12 (33%) | 8 (22%) | 16 (44%) | 0.7 s | $0.041 |
| LLM + exact source text (perfect retrieval) | 34 (94%) | 2 (6%) | 0 | 0.7 s | $0.038 |
| InterfaceDNA, prompt v1 | 30 (83%) | **0** | 6 (17%) | 2.7 s | $0.083 |
| InterfaceDNA, prompt v2 | **36 (100%)** | **0** | 0 | 2.9 s | $0.097 |
| Rules, gold intent (no LLM) | 36 (100%) | 0 | 0 | 0.001 s | $0 |

Charts:
- `docs/figures/benchmark_accuracy.svg`: outcome by condition
- `docs/figures/benchmark_by_type.svg`: accuracy by question type
- `docs/figures/benchmark_latency.svg`: latency
- `docs/figures/benchmark_cost.svg`: cost

## Accuracy by question type (%)

| Type | LLM only | LLM + source | InterfaceDNA v1 | InterfaceDNA v2 | Rules, gold intent |
|---|---|---|---|---|---|
| clash (6) | 0 | 83 | 100 | 100 | 100 |
| prereq (4) | 25 | 75 | 50 | 100 | 100 |
| overlap (4) | 25 | 100 | 0 | 100 | 100 |
| offered (4) | 0 | 100 | 100 | 100 | 100 |
| deadline (4) | 0 | 100 | 100 | 100 | 100 |
| fulltime (2) | 50 | 100 | 100 | 100 | 100 |
| holds (4) | 100 | 100 | 100 | 100 | 100 |
| hours (4) | 75 | 100 | 100 | 100 | 100 |
| degree (4) | 50 | 100 | 100 | 100 | 100 |

## What the results show

1. **On its own, the LLM can't answer most of these questions, and it guesses on some of them.**
   - **What it did well:** it answered questions about the pasted record (holds, registered hours) well.
   - **What it couldn't answer:** it had no access to section times, the current schedule or the Registrar calendar, so it either declined (16 questions) or gave a wrong answer with confidence (8). The wrong answers included prerequisites marked as met when they weren't, and credit allowed for course pairs the catalog excludes.
   - **Hedged guesses:** in 3 more cases it marked itself unsure but still produced a value. For example, it gave a Spring 2027 refund deadline of 2027-01-22; the real date is 2027-02-01.
2. **Giving the LLM the exact source text fixes most of it, but not all.** With perfect retrieval it reached 94%, but it still made 2 confident errors:
   - it called a real time clash "no clash" (clash02);
   - it misread a prerequisite (prereq03).

   Even with the right text in front of it, the LLM still has to interpret that text, and here it got the interpretation wrong.
3. **InterfaceDNA never gave a wrong answer.**
   - **When it missed (prompt v1), it said nothing rather than something false.** All 6 misses with prompt v1 were routing errors: the LLM sent "Can I earn credit for both…?" and "Do I meet the prerequisites…?" to a page that doesn't check those things. That page then said nothing about them instead of making something up.
4. **Prompt ablation:** two added few-shot examples took InterfaceDNA from 83% to 100%. They cover credit overlap and prerequisites, and use different courses from the benchmark questions.
   - **Intent accuracy:** the LLM picked the expected task 72% of the time with v1 and 89% with v2. With v2, the remaining mismatches still led to a page that answered the question correctly, for example `course_info` instead of `course_fit` for a degree question.
5. **Separating the two stages (the rules-with-gold-intent condition):**
   - The rules answer every question correctly when they get the right task, so the only remaining error source is the LLM's understanding of the question.
   - This condition reads the same sources as the gold answers. It shows that the system is wired correctly and reads its sources faithfully; it doesn't show that those sources are complete.
6. **Cost and speed:**
   - **Cost:** InterfaceDNA costs about twice as much per question as a single LLM call, because its system prompt (intent definitions and examples) is long. That still comes to under $0.10 per 100 questions at Groq list prices.
   - **Speed:** its median latency is about 3 seconds, compared with under 1 second for a plain LLM call.

## Caveats

- **Small sample:** one run of 36 questions. LLM output varies between runs even at temperature 0. In an earlier, interrupted run, "LLM only" scored 36% and "LLM + source text" scored 94%, consistent with the numbers above.
- **Latency outliers:** the slowest InterfaceDNA calls (5 over 10 s with v1, 12 with v2) include waiting time from the app's API client retrying Groq's free-tier rate limit. Medians aren't affected, and medians are what the table reports. The script now turns off that internal retry so that future runs time only the successful call.
- **No ChatGPT:** ChatGPT itself wasn't called. "LLM only" uses the same model as the app, so the comparison isolates the effect of adding the rules.
- **Run setup:** "LLM only" ran in two sittings on the same day, after a temporary API error. The settings and questions were identical in both.
- **Prompt v2 was written after seeing v1's failure types.** Its new examples use other courses, but a held-out question set would be a stronger test.

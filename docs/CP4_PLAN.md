# Checkpoint 4 Plan

Due: December 3, 11:30 pm
Repo: https://github.com/aborle3201/InterfaceDNA-IS492 (work on the `main` branch)

We work one after another: Sakshi, then Anisha, then Aabha. When you finish your part:
1. Push your work to `main`.
2. Tick your boxes below.
3. Write a short note for the next person at the bottom of this file.

## What we are trying to show

Our professor asked how InterfaceDNA is better than ChatGPT or the normal university websites.

Our answer: InterfaceDNA checks a student's plan against their own record and the real UIUC rules. It shows where every answer comes from, and it doesn't guess.

To prove it, we test the same tasks three ways:
- with InterfaceDNA
- with ChatGPT
- with the normal university websites (Course Explorer, the catalog and the Registrar pages)

We test with real students (a user study) and with a set of questions that have known answers (a benchmark).

## New features

1. **Registration planner.** A student picks courses for a term. The app shows whether the courses clash in time, overlap in content, are missing prerequisites, or were already taken. It also checks the total hours (including the F-1 minimum for international students) and any holds, and shows what the courses do for the degree.
2. **Course and career fit.** For one course, the app shows which degree requirement it fills, what it unlocks next, and how it fits a career goal like "ML engineer". A student can also ask which courses suit a goal.
3. **Comparison page.** Shows the same task done in ChatGPT, on the university websites and in InterfaceDNA, with our study results.

## Tasks

### 1. Sakshi: new features, data and website deployment

- [x] Pull real class times and course descriptions from Course Explorer
- [x] Build the registration planner
- [x] Build the course and career fit feature
- [x] Teach the AI the two new kinds of questions
- [x] Add simple pages for both features (Anisha will improve them)
- [x] Write tests for the new features
- [x] Put the website online on Render (setup file is ready; needs a Render account) — live at https://interfacedna.onrender.com
- [x] Write the Methodology section of the report (`docs/report_parts/methodology.md`)

### 2. Anisha: design, study materials and running the study

- [x] Improve the planner and course-fit pages:
  - [x] a weekly calendar view of the classes
  - [x] progress bars for the degree
  - [ ] make sure the pages are easy to use and accessible
- [x] Build the comparison page (fill in the numbers after the study) — page at `#/compare` shows the study results
- [x] Prepare the study materials in `docs/study_materials/`:
  - [x] study steps (protocol)
  - [x] consent form
  - [x] 4–6 tasks for participants
  - [x] usability questionnaires (SUS and UMUX-Lite)
  - [x] rating questions on trust, usefulness and confidence
  - [x] interview questions
  - [x] a spreadsheet template for the results
- [x] Find 8–10 students to take part (the whole team helps) — 10 participants
- [x] Try the study with 1 student first, then run it. Every participant tries all three ways, in a different order. — run Dec 2 with 10 participants; no separate pilot, 3 of 6 orders used (see protocol.md)
- [x] For each participant and task, record:
  - [x] whether they finished the task
  - [x] how long it took
  - [x] mistakes, including wrong information they believed
  - [x] questionnaire answers
  - [x] interview notes — 10 participants, in `docs/study_materials/interviews/` and `data/interview_codes.csv`

  Save the results as CSV files in `docs/study_materials/data/`.
- [x] Write the "Evaluation Design" section, and the part of "Results" about what participants said

### 3. Aabha: benchmark, results, final report and slides

- [x] Benchmark (`docs/study_materials/benchmark/`):
  - [x] write 30–40 questions with correct answers from our sources — 36 questions
  - [x] ask InterfaceDNA and ChatGPT the same questions — same model on its own stands in for ChatGPT (no OpenAI key)
  - [x] also compare InterfaceDNA's AI on its own against AI plus our rules
  - [x] measure accuracy, made-up facts, response time and cost
  - [x] group the mistakes by type — `benchmark/RESULTS.md`, `results/errors.csv`
- [x] Analyse the study results:
  - [x] task success
  - [x] time taken
  - [x] questionnaire scores
  - [x] statistical tests — Friedman and Wilcoxon, `data/stats_results.csv`
- [x] Make charts and an architecture diagram in `docs/figures/` — architecture, 4 study charts and 4 benchmark charts
- [ ] Write `docs/FINAL_REPORT.md` (3,500–4,500 words):
  - [ ] Abstract, Introduction and Related Work
  - [ ] Results, Limitations and Ethics, and Conclusion
  - [ ] add Sakshi's and Anisha's sections
  - [ ] APA references and appendices
- [x] Final check:
  - [x] the website link works
  - [x] the README links to the report and the website
  - [x] all tests pass — 65 pass
- [ ] Make the 8-slide presentation (8 minutes max). All three of us present.

## Rules for everyone

- Pull the latest `main` before you start.
- Run the tests before you push: `python -m pytest tests -q`
- Student records are made up, and actions are only simulated. University rules must always come from a real source.
- Report authors: Aabha Borle, Sakshi Katolkar, Anisha Kango.

## Status on Dec 3 (evening)

**Done**
- **Website:** online, with the Compare page showing the study results.
- **User study:** run with 10 participants. Task results, surveys, interviews and statistical tests are all in `docs/study_materials/`.
- **Benchmark and prompt ablation:** finished; see `docs/study_materials/benchmark/RESULTS.md`.
- **Figures:** all charts are in `docs/figures/`.

**Still open**
- **Report:** update `FINAL_REPORT.md` with the study results, statistics and benchmark.
- **Slides:** the 8-slide deck.
- **Task wording:** the study team should add the exact task wording read to participants to `tasks.md`, and confirm the pilot note in `pilot_log.md`.

## Handoff notes

### Sakshi to Anisha (Nov 23)

**Done**
- **Class times:** real Fall 2026 and Spring 2027 class times and course descriptions from Course Explorer, in `app/sources/sections.json`.
- **Registration planner:** checks time clashes, content overlap, prerequisites, repeats, hours, the F-1 minimum, holds and degree progress. It also suggests one weekly schedule with no clashes.
- **Course and career fit:** shows the degree requirement a course fills, what it unlocks and how it fits a career goal. It can also suggest courses for a goal.
- **Pages:** two new services on the dashboard, "Plan my registration" and "Course fit & career goals". The planner page also has a form that checks courses without using the AI.
- **Tests:** all 65 pass.
- **Report section:** Methodology, in `docs/report_parts/methodology.md`.

**Still to do:** put the website online.
1. In Render, choose New → Blueprint and connect this repo.
2. Enter the Groq API key when Render asks for it.
3. Paste the website link here.

**How to run it**
```bash
cd app
python db.py
uvicorn server:app --reload
```
Then open http://127.0.0.1:8000.

**Good examples to try** (set the term at the top to Spring 2027)
- Alex (S00001): plan CS 411 and CS 425. The plan works, and the app shows a weekly schedule.
- Jordan (S00003): any plan. It is blocked by two holds on his account.
- Maya (S00002): ask "What should I take next spring to become a data analyst?"
- Alex: ask "How does CS 441 help me become an ML engineer?"

**Notes for Anisha**
- **Calendar:** the class times come back in `result.schedule`. Each item has the course, days, start and end time, and location.
- **Progress bars:** the degree progress for each course is in `result.plan.contributions`.
- **Page code:** the current simple tables are `scheduleTable()` and `recommendationsTable()` in `app/assets/app.js`.

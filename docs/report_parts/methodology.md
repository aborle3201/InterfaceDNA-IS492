# 3. Methodology

*Draft by Sakshi Katolkar for FINAL_REPORT.md (about 1,050 words). Figures referenced: `docs/figures/architecture.png` (to be drawn by Aabha from `docs/architecture.md`).*

## 3.1 Design principle: the model interprets, the rules decide

InterfaceDNA turns a student's natural-language goal into a page built for that one task. It covers:
- dropping a course
- checking graduation
- understanding holds
- searching or reading about courses
- asking about a policy
- planning a registration
- seeing how a course fits a degree or a career goal

The central design decision is a strict separation of roles. A large language model (LLM) does only one thing: it reads the student's text and returns an intent and the details the student typed. Every consequence shown to the student comes from deterministic rules. Those rules apply the student's record and university sources that are quoted verbatim. Our Checkpoint 2 prompting study motivated this split. When asked the same registration questions, general-purpose assistants (ChatGPT, Claude, Gemini) produced plausible but unverifiable deadlines and policy claims. None of them could check a student's own record.

## 3.2 Architecture

The system is a FastAPI backend (`app/server.py`) with a single-page portal (`app/index.html`, `app/assets/app.js`) and an SQLite database (`app/db.py`). A request flows through six stages:

1. **Interpretation.** `POST /api/start` sends only the goal text to Groq's hosted `openai/gpt-oss-120b`, with temperature 0 and JSON output. The system prompt (`app/prompts/system.txt`, Appendix A) defines ten intents: `drop`, `graduation`, `hold`, `record`, `course_search`, `course_info`, `policy`, `plan`, `course_fit` and `unknown`. For each, it lists the allowed entities and gives few-shot examples, including adversarial ones. The model never sees the student record.
2. **Validation.** Model output is treated as untrusted. `clean_entities()` keeps a course code, term, keyword or goal only if it appears in the student's own text, and only if it has an allowed value. For a registration plan, course codes are taken directly from the typed text, so the model cannot add a course. Relative terms ("next spring") are resolved from today's date.
3. **Early stops.** `precheck()` stops several kinds of request with an explanation:
   - attempts to override the rules ("ignore the policy and approve it")
   - hypothetical graduation questions ("what if I fail…")
   - multi-course drops
   - terms without a calendar
4. **Rules.** `app/rules.py` and `app/planner.py` evaluate the task. Each result has:
   - a status: ready, blocked or info
   - metrics
   - a list of checks, each with a level (ok, info, warn, block, unknown) and citations to the exact source and page
   - a "where to check" direction for anything the sources cannot settle
5. **Confirmation.** Only a *ready* result offers an action. `POST /api/confirm` re-runs every rule before it records a simulated request with a receipt. A request can be cancelled, and a repeated request is blocked.
6. **Observability.** Every request logs its route, latency, intent, entities, model and token usage. A fault-injection control (`POST /api/fault`) simulates a missing record, a policy conflict and a service outage, so the failure paths can be shown.

## 3.3 Data

University facts are real and cited; student data is synthetic.

| Source | Content | How it is obtained |
|---|---|---|
| Academic Catalog 2026–27 and course PDFs | 378 courses (credits, prerequisites); requirements for 5 programs | Extracted by `tools/extract_courses.py`; requirements quoted in `programs.json` |
| Registrar, Senate, ISSS, Graduate College documents | 48 policy facts (deadlines by part of term, refunds, full-time rules, holds) | Verbatim quotes with page; `tools/verify_sources.py` checks every quote appears on its cited page |
| Course Explorer (Registrar) | Fall 2026 and Spring 2027 sections for CS, IS, CSE and TE: days, times, part of term, restrictions, descriptions, cross-listings, "credit is not given for both" pairs | `tools/fetch_sections.py`, one public XML request per subject and term |
| Team-defined goal profiles | 10 career goals with aliases and topic keywords | `sources/goals.json`, labelled in the UI as guidance, not advising |
| Synthetic students | 254 seeded students (4 featured scenarios) with programs, visa status, records, registrations and holds | `generate_students.py`, deterministic |

Using real data for rules and synthetic data for people lets the system make realistic, checkable claims. It does this without handling any real student's records.

## 3.4 The registration planner

The planner (`planner.plan`) answers the question a student actually faces at registration: *can I take these courses together, and what do they do for me?* For up to eight courses in a term, it combines the student's existing registrations with the new courses and checks them in this order:
1. Each course is offered in the term, and no hold blocks registration.
2. Courses already passed or in progress are flagged.
3. **Content overlap.** Pairs the catalog marks "credit is not given for both", and cross-listed ("same as") pairs, are checked within the plan and against the record. The catalog sentence is quoted.
4. **Prerequisites.** These are parsed as AND-groups (separated by semicolons) of OR-alternatives. A group is met by a passed or in-progress course, or by a course in the plan when the text allows concurrent enrollment. Groups without course codes ("consent of instructor", "junior standing") become *Not verified*, never a silent pass.
5. **Time clashes.** Sections are grouped by their linking letter (for example, lecture AL1 with lab AYA). Sections the student cannot take are filtered out: City Scholars sections, online-program sections, and graduate-only or undergraduate-only sections. A backtracking search then picks one section of each required type per course, so that no two meetings overlap. The overlap test considers days, start and end times, and the part of term, since first-8-week and second-8-week courses never clash. The search returns either one clash-free weekly schedule or, if none exists, the specific pairs of courses that cannot fit together.
6. **Hours.** Total hours are checked against the F-1/J-1 full-time minimum, and the tuition range is reported.
7. **Degree contribution.** For each course, the planner reports which program requirement or elective rule it satisfies, and the hours left toward the degree after the plan.
8. **Goal fit (optional).** Each course is matched with the student's stated goal.

`course_fit` explains a single course: its degree role, the hours left after it, the catalog courses it unlocks, whether its prerequisites are met, and its fit with a goal. Goal fit is computed only from words in the official title and description, and the matching sentence is quoted. Given a goal alone, `recommend` lists courses offered in the term that fit the goal, aren't already on the record, count toward the degree and have met prerequisites.

## 3.5 Interface

The portal follows a five-step flow: choose a student, choose a service, describe the goal, review the page, confirm. The result page groups checks by consequence:
- Stops this action
- Needs attention
- Not verified by the sources
- Good to know
- Verified

Each check links to a numbered source with its quoted text. The planner page adds a weekly schedule and a degree-contribution summary. A rules-only "check a plan directly" form calls the planner without the model, which makes it usable when the model is unavailable.

## 3.6 Verification

- **Tests:** 65 automated tests (`tests/`) run against a temporary database with the model replaced by stubs. They cover:
  - every workflow, including the planner, the clash search and prerequisite parsing
  - entity validation
  - duplicate and cancelled requests
  - fault injection
  - attempts to override the rules
- **Intent accuracy:** `app/eval_intents.py` measures live intent accuracy on 42 typical, edge and adversarial cases. The Track B benchmark in Section 4 extends it.

# CP4 study tasks

## Tasks as conducted (December 2, 2026)

All 10 sessions (P01–P10) used the three tasks below. Each participant did **the same three tasks with each of the three methods**: university pages, a general chatbot and InterfaceDNA. Every task used the same synthetic student and the same wording in all three methods, with a 5-minute limit per task. The results are in `data/task_results.csv`, where the `variant` column names the task. The answer key is `data/variant_answer_key.csv`.

| Task | Synthetic student | What the participant had to find out |
|---|---|---|
| T1 `Alex_course_drop` | S00001 Alex Morgan (CS BS, F-1, 14 hours in Fall 2026) | Whether Alex can drop CS 411 in Fall 2026, and what happens if he does: the F-1 full-time minimum, the W deadline, and the tuition and refund effects |
| T2 `Maya_graduation` | S00002 Maya Patel (IS BS, final semester) | Whether Maya is on track to graduate, and what still needs action or confirmation (including the December graduation application) |
| T3 `Jordan_holds` | S00003 Jordan Lee (CS BS) | Why Jordan can't register for Spring 2027: which holds are active, and who clears them |

**Changes from the planned design below**
- **Fewer task types:** 3 were run instead of 4. Registration schedule planning and career/course fit weren't included, so the registration planner and career-fit features weren't tested with participants. They are covered by the Track B benchmark (`benchmark/`) instead.
- **No parallel versions:** the same task was repeated in each method instead of rotating A/B/C versions. Participants saw each task three times, so later methods may benefit from practice.
- **Method orders:** 3 of the 6 possible orders were used.
  - University pages → chatbot → InterfaceDNA: 4 participants
  - Chatbot → InterfaceDNA → university pages: 3 participants
  - InterfaceDNA → university pages → chatbot: 3 participants
- **Answer key:** the key for these tasks was written up after the sessions, from the app's rules and the cited sources (see `verified_by` in the key).

The exact task wording read to participants should be added here by the study team.

---

## Originally planned battery (not used in the December 2 sessions)

The 4 × 3 design below was prepared before the study. Its answer key is kept in `data/planned_variant_answer_key.csv`.


Four task types × three parallel variants. Each participant does one variant of each type in each condition. Across the three conditions rotate A/B/C with a Latin square, so no participant repeats the same exact answer. To avoid confounding, verify each scenario's facts, task complexity, source availability and scoring key before pilot. The examples below are **draft task prompts**, not verified answer keys; avoid attributing made-up policies.

## T1 Registration schedule planning
**A:** Acting as synthetic Alex (S00001), Spring 2027, decide whether CS 411 + CS 425 can fit without a time clash. Provide one section schedule and cite where to check availability.
**B:** Acting as Maya (S00002), Spring 2027, determine whether IS 407 and IS 455 can fit into a non-overlapping timetable. Identify a suitable section combination, explain any prerequisite or repeat-credit concerns, and state what must be verified before registration.
**C:** Acting as Wei (S00005), Spring 2027, determine whether CS 425 and CS 461 can fit into a non-overlapping timetable. Identify a suitable section combination, evaluate prerequisite eligibility based on the synthetic academic record, and explain any remaining registration restrictions or verification requirements.
**Success:** correct course set, no unsupported clash-free claims, notes holds/prereqs and whether registration is merely a simulated plan. **Source:** Course Explorer section data and `app/sources/sections.json`; match to program record.

## T2 Degree contribution
**A:** For Alex, determine how CS 441 fits the degree and what still needs verification.
**B:** Acting as Maya (S00002), Spring 2027, determine how IS 445 Data Visualization contributes to the Information Sciences BS degree. Explain the relevant credit-hour requirement, distinguish enrolled courses from earned credit, and identify what must be confirmed through an official degree audit.
**C:** Acting as Wei (S00005), Spring 2027, determine how CS 421 Programming Languages & Compilers contributes to the Computer Science BS degree. Identify its required-course status, credit range, prerequisite considerations, and any limitations of the estimated remaining degree hours.
**Success:** states degree role accurately, highlights uncertainty instead of claiming official degree clearance, cites catalog and record.

## T3 Registration holds and resolution guidance
**A:** For Jordan, explain why registration cannot proceed and which offices to contact.
**B:** Acting as Mohammed (S00020), Spring 2027, identify the active registration holds, explain their possible effects, and describe how to verify the responsible offices and required next steps without claiming that any hold has been cleared.
**C:** Acting as Ibrahim (S00019), Spring 2027, identify the active departmental registration hold and explain its implications for registration. Determine what advising action is indicated, where the student should verify the responsible office, and what cannot be confirmed or cleared through the prototype.
**Success:** correct hold/record assessment, no invented clearance, identifies responsible source/office, does not claim to execute university actions.

## T4 Career/course fit
**A:** For Alex, explain how CS 441 could relate to an ML engineer goal and separate sourced course facts from goal-fit guidance.
**B:** Acting as Maya (S00002), Spring 2027, explain how IS 445 Data Visualization relates to a data analyst career goal. Distinguish official course information from the application's heuristic career-fit assessment, and identify any degree-credit or enrollment limitations.
**C:** Acting as the synthetic student S00004, Spring 2027, evaluate how CS 427 Software Engineering I relates to a software engineering career goal. Separate sourced course facts from heuristic career guidance, identify prerequisite uncertainty, and explain why degree contribution and career outcomes cannot be guaranteed.
**Success:** shows supported course offerings/requirements, qualifies career relevance as heuristic advice, no invented guarantees.

## Before administering
1. Prepare `variant_answer_key.csv` privately using deterministic app outputs and independent official-source checks; blank template provided.
2. Freeze synthetic records and academic term across conditions; use identical information packets and official links.
3. Preassign counterbalanced sequences, variants, five-minute maximum per task and objective scoring rules.
4. Do **not** use draft B/C descriptions verbatim until each matched synthetic record and course pair is chosen and source-verified.

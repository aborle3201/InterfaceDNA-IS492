# CP4 Study task battery and equivalence design

Four task types × three parallel variants. Each participant does one variant of each type in each condition. Across the three conditions rotate A/B/C with a Latin square, so no participant repeats the same exact answer. To avoid confounding, verify each scenario's facts, task complexity, source availability and scoring key before pilot. The examples below are **draft task prompts**, not verified answer keys; avoid attributing made-up policies.

## T1 Registration schedule planning
**A:** Acting as synthetic Alex (S00001), Spring 2027, decide whether CS 411 + CS 425 can fit without a time clash. Provide one section schedule and cite where to check availability.
**B:** Acting as the supplied matched synthetic student record, Spring 2027, evaluate the course pair in the B task packet. Report any clashes, prerequisites and holds.
**C:** Same as B using distinct but equivalently constrained courses in the C task packet.
**Success:** correct course set, no unsupported clash-free claims, notes holds/prereqs and whether registration is merely a simulated plan. **Source:** Course Explorer section data and `app/sources/sections.json`; match to program record.

## T2 Degree contribution
**A:** For Alex, determine how CS 441 fits the degree and what still needs verification.
**B:** For Maya, evaluate the degree contribution of a course from the matched synthetic record and catalog.
**C:** For a third matched synthetic profile, assess a different course with equivalent source coverage.
**Success:** states degree role accurately, highlights uncertainty instead of claiming official degree clearance, cites catalog and record.

## T3 Registration hold / unavailable record
**A:** For Jordan, explain why registration cannot proceed and which offices to contact.
**B:** For a matched synthetic profile with documented holds, explain blocks and next steps.
**C:** For a matched synthetic record with deliberately unavailable audit information, explain what cannot be confirmed.
**Success:** correct hold/record assessment, no invented clearance, identifies responsible source/office, does not claim to execute university actions.

## T4 Career/course fit
**A:** For Alex, explain how CS 441 could relate to an ML engineer goal and separate sourced course facts from goal-fit guidance.
**B:** For Maya, investigate relevant options for a data analyst goal, with course descriptions and prerequisites.
**C:** Use a second goal/profile combination with similarly documented course descriptions.
**Success:** shows supported course offerings/requirements, qualifies career relevance as heuristic advice, no invented guarantees.

## Before administering
1. Prepare `variant_answer_key.csv` privately using deterministic app outputs and independent official-source checks; blank template provided.
2. Freeze synthetic records and academic term across conditions; use identical information packets and official links.
3. Preassign counterbalanced sequences, variants, five-minute maximum per task and objective scoring rules.
4. Do **not** use draft B/C descriptions verbatim until each matched synthetic record and course pair is chosen and source-verified.

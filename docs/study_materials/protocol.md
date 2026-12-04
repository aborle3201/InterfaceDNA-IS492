# InterfaceDNA CP4 — Within-subjects study protocol

**Status:** The study was run on December 2, 2026 with 10 participants (P01–P10). The section "As conducted" below records how the sessions actually differed from this plan. **Target:** 8–10 adult student volunteers. **Conditions:** InterfaceDNA (I), general ChatGPT (C), university websites (W). University sites include Course Explorer, Academic Catalog and Registrar/ISSS pages. Use synthetic student profiles only. Apply university/course facts only if supported by the repo's cited source data. Obtain instructor guidance about whether ethics review/consent requirements apply before recruitment; this is a course prototype study, not blanket IRB approval.

## Research questions and hypotheses
- RQ1: Which condition has higher task completion and fewer unsupported claims?
- RQ2: Which condition reduces time while preserving correct, source-backed actions?
- RQ3: How do perceived trust, usefulness and confidence differ? Record counterexamples and negative experiences.

## Participants and assignment
Recruit 8–10 adult UIUC students with varied familiarity with registration; recruit voluntarily without course-credit pressure. Use anonymous IDs P01–P10. Everyone uses all three conditions. Rotate condition order using the balanced six permutations below; assign sequentially or randomize from them: ICW, IWC, CIW, CWI, WIC, WCI; for P07–P10 repeat the first four, rotating task order where possible. Do not collect names, netIDs, student IDs, visa status, real transcripts or private records in the study files.

## Setup and materials
Prepare exactly the same synthetic student packet (course enrollments, completed credits, holds and program) for each task in each condition. For ChatGPT paste the same packet and task prompt; allow the same source-link appendix that is available to the other conditions, but do not provide InterfaceDNA-derived answers. For web, give the same packet and official entry links; do not let users access real personal accounts. InterfaceDNA is set to matching persona and term. Read the participant instructions verbatim and avoid giving hints or correcting mistakes during timed tasks. Use tasks.md as the task bank and answer key; validate task facts with the actual app and source documents before the pilot.

## Sequence (~40–60 minutes; pilot may be longer)
1. Explain voluntary participation, recording, withdrawal and data handling. Obtain documented consent before any collection. Assign anonymous ID.
2. Pre-study: collect optional self-rated experience with course registration (1–5), no identifiers.
3. For each condition in the assigned order, present four equivalent **variants** (A/B/C, see tasks.md), matched by type and difficulty, not the same exact question repeated. Read prompt, start timer when participant begins, end when they announce final answer or reach 5-minute cap per task. Collect success (0/1), elapsed seconds, unsupported assertion count, action/confirmation errors and a short note. Ask confidence after each task (1–5).
4. After each condition: administer SUS (10 items), UMUX-Lite (2 items), trust and usefulness Likert (1–5). Alternate presentation order of condition-neutral questions if practical.
5. After all three conditions, conduct 5-minute semistructured interview. Invite specific examples and criticisms.
6. Debrief that records and actions were synthetic. Ask permission to retain anonymous notes. Store CSV with no identities in `docs/study_materials/data/`.

## Scoring and analysis
Use an answer key independently verified from source citations, not the model's own response. Record full/partial/incorrect separately in notes, but binary success must meet all pre-specified criteria. SUS: odd-numbered items contribute (answer−1), even items (5−answer), multiply total by 2.5 for 0–100. UMUX-Lite: save raw responses; report the specific two-item transform used (if converting, use a documented validated scoring approach) and do not claim it is SUS. Trust/usefulness/confidence: mean of 1–5 items, report participant-level paired differences and distributions. Use medians/IQR for time and error counts, per-condition success denominators, and exploratory paired tests appropriate to sample (Friedman for three related conditions or pre-specified pairwise Wilcoxon, note multiple-testing and small sample limitations). No causal/general-population claims with n≈8–10.

## Privacy and integrity
Do not record screen, audio or identifiable responses without separate consent. Never upload participant chats to public GitHub. Because ChatGPT inputs may be processed by a third-party provider, use synthetic task packets only and inform participants. Consent forms and signed sheets stay private, not in the public repository. Raw anonymous CSV should remain uncommitted until the team and instructor agree it is safe to release; otherwise share aggregates and a blank template publicly. Record deviations, network outages and excluded trials rather than silently deleting them.

## As conducted (December 2, 2026)

- **Participants:** 10 student volunteers, with anonymous IDs P01–P10.
- **Methods:** all three per participant: university pages, a general chatbot and InterfaceDNA.
- **Tasks:** the four planned task categories:
  - T1 registration schedule planning
  - T2 degree contribution
  - T3 registration holds
  - T4 course and career fit

  The same categories were used in every method (see `tasks.md`). Participants therefore saw each category three times, which may have helped them in later methods.
- **Method order:** 3 of the 6 planned orders.
  - University pages → chatbot → InterfaceDNA: 4 participants
  - Chatbot → InterfaceDNA → university pages: 3 participants
  - InterfaceDNA → university pages → chatbot: 3 participants
- **Measures:** as planned, with a 5-minute cap per task. 6 of 120 trials hit the cap.
  - per task: success, time, unsupported claims, errors, confidence, whether sources were checked
  - per method: SUS, UMUX-Lite, trust, usefulness, confidence, source clarity
  - after all methods: a semistructured interview
- **Pilot:** no separate pilot was recorded (see `pilot_log.md`).
- **Analysis:** `analyze_study.py` (descriptive) and `stats_tests.py` (Friedman across methods, pairwise exact Wilcoxon with Holm correction). Results are in `data/stats_results.csv`.
- **Limitations from these changes:**
  - repeating the same task categories makes later methods easier;
  - the order balancing is only partial;
  - there was no pilot;
  - with n = 10, the results are exploratory.

## Pilot readiness checklist (as planned)
- [ ] Instructor agrees to recruitment/consent plan
- [ ] Source-backed answer key checked for all 12 task variants
- [ ] InterfaceDNA / ChatGPT / websites reachable and configured
- [ ] One consenting participant pilot completed (no separate pilot recorded)
- [ ] Pilot timing, ambiguities and navigation issues logged
- [ ] Task wording and study instructions frozen before the full study
- [x] Eight to ten consenting participant sessions completed (10 sessions, December 2, 2026)

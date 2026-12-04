# CP4 Study Tasks

## Tasks as Conducted

All 10 participants completed the same four general academic-planning tasks using three different methods:

1. University academic resources / official university pages
2. A general-purpose chatbot
3. InterfaceDNA

The purpose of the study was to compare how each method supported task completion, navigation, source verification, confidence, trust, and usability.

Each participant worked through the same task categories in all three conditions. A maximum of five minutes was allowed per task.

The quantitative results are stored in:

- `data/task_results.csv`
- `data/survey_results.csv`

The qualitative interview responses are stored separately in the study materials.

---

## T1 — Registration Schedule Planning

Participants were asked to determine whether a proposed set of courses could fit into a student’s schedule without a time conflict.

A representative scenario involved planning courses such as CS 411 and CS 425 for a synthetic student.

Participants needed to:

- identify relevant course sections and meeting times,
- determine whether the courses had a time conflict,
- consider prerequisites or registration restrictions,
- distinguish a proposed schedule from confirmed registration availability,
- identify where live seat availability should be verified.

### Success Criteria

A successful response:

- correctly identified whether the proposed schedule had a conflict,
- avoided claiming that seats were available unless verified,
- recognized relevant prerequisite or registration conditions,
- identified an official university source for final verification.

---

## T2 — Degree Contribution and Academic Progress

Participants were asked to determine how a course contributed to a synthetic student’s degree requirements and what still needed to be verified.

Representative scenarios involved courses such as CS 441 or IS 445 and their relationship to a student’s degree program.

Participants needed to:

- identify the relevant degree requirement or category,
- distinguish completed, in-progress, and planned coursework,
- interpret degree-progress information,
- identify limitations of the estimate,
- recognize that the prototype was not an official degree audit.

### Success Criteria

A successful response:

- correctly identified the course’s likely degree contribution,
- distinguished earned credit from in-progress or planned credit,
- avoided claiming official graduation clearance,
- identified the university catalog or degree audit as the final verification source.

---

## T3 — Registration Holds and Restrictions

Participants were asked to determine why a synthetic student could not proceed with registration.

The task involved identifying active holds or registration restrictions and determining what the student should do next.

Participants needed to:

- identify active registration holds,
- explain their possible effect on registration,
- determine the appropriate next step,
- identify where the responsible office or requirement should be verified,
- avoid claiming that a hold had actually been removed.

### Success Criteria

A successful response:

- correctly identified the relevant hold or restriction,
- explained its likely registration impact,
- directed the student to an appropriate official verification source,
- did not claim that InterfaceDNA had cleared the hold.

---

## T4 — Course and Career Fit

Participants were asked to evaluate how a course might relate to a student’s academic or career goal.

Representative examples included evaluating courses for goals such as data analytics, machine learning, or software engineering.

Participants needed to:

- identify relevant course topics or skills,
- distinguish official course information from interpretive career guidance,
- explain why a course might be useful for a particular goal,
- avoid guaranteeing career outcomes,
- identify academic or enrollment limitations separately.

### Success Criteria

A successful response:

- grounded course information in official course descriptions,
- clearly separated sourced facts from career-fit interpretation,
- avoided unsupported claims about employment or career outcomes,
- identified academic requirements that still needed verification.

---

## Study Conditions

### University Pages

Participants used official university resources such as Course Explorer, academic catalogs, degree requirement pages, and other relevant university information.

This condition represented the traditional approach where students manually locate and combine information across multiple university resources.

### General Chatbot

Participants used a general-purpose conversational AI system to work through the same academic-planning tasks.

This condition represented an AI-based approach without direct access to the structured synthetic student record or InterfaceDNA’s deterministic academic checks.

### InterfaceDNA

Participants used the InterfaceDNA prototype.

InterfaceDNA combined:

- synthetic student context,
- natural-language intent interpretation,
- official-source academic information,
- deterministic checks,
- task-specific adaptive interfaces,
- explicit uncertainty and source information.

---

## Measures

For each condition, the study collected or evaluated:

- task success,
- time on task,
- errors,
- unsupported claims,
- participant confidence,
- source-checking behavior,
- SUS usability responses,
- UMUX-Lite responses,
- trust,
- usefulness,
- source clarity.

Participants also completed a semistructured interview examining:

- which approach felt easiest,
- trust and credibility,
- source transparency,
- moments of uncertainty,
- rephrasing or repeated searching,
- schedule visualization,
- interpretation of degree progress,
- high-stakes decision making,
- suggested improvements.

---

## Method Order

Three different condition orders were used across participants to reduce the effect of always seeing the methods in the same sequence.

The orders were:

1. University pages → General chatbot → InterfaceDNA
2. General chatbot → InterfaceDNA → University pages
3. InterfaceDNA → University pages → General chatbot

Participants were distributed across these three orders.

Because the same task categories were repeated across conditions, some learning or practice effects may still have occurred. This is treated as a study limitation.

---

## Study Limitations

- **Sample:** 10 participants is a small sample, so the results are exploratory and don't generalize to all students.
- **Repeated tasks:** the same four task categories were used with every method, so participants may have improved through practice in later methods.
- **Order balancing:** only 3 of the 6 possible method orders were used.
- **No pilot:** there was no separate pilot session before the study.
- **Scope of InterfaceDNA:** it is a planning and decision-support prototype. It doesn't register students, check live seat availability, replace an official degree audit, clear holds, give authoritative immigration guidance, or guarantee academic or career outcomes. Participants were asked to treat it that way.

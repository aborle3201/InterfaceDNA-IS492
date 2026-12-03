# InterfaceDNA: Comprehensive Evaluation and Final Report

**Authors:** Aabha Borle, Sakshi Katolkar, Anisha Kango  
**University:** University of Illinois Urbana-Champaign

### Live Application

InterfaceDNA is publicly deployed on Render.

**Live Demo:** https://interfacedna.onrender.com

The application uses synthetic student records and simulated
academic actions. No real university records are modified.

## Abstract

University academic planning requires students to interpret course catalogs, registration information, degree requirements, and institutional policies across multiple systems. InterfaceDNA is a personalized academic assistance interface that combines natural-language understanding with deterministic rules and source-grounded university information. A large language model identifies the student's request, while rule-based components evaluate synthetic academic records and display task-specific explanations, warnings, and visualizations.

The system supports registration planning, degree contribution checks, registration holds, and course-to-career guidance. Technical validation includes 65 automated tests and 12 scenario-based application dry runs, which identified limitations involving prerequisite verification, planned credits, and degree-rule wording. The project also establishes a comparative evaluation protocol involving InterfaceDNA, ChatGPT, and official university websites.

This report documents the system architecture, evaluation methodology, technical findings, and limitations. Comparative effectiveness remains subject to completed empirical measurements. The project illustrates how language interfaces can be paired with explicit evidence and controlled decision logic in consequential academic workflows.

## 1. Introduction

University students frequently need information from multiple institutional systems to make academic decisions. Course catalogs describe prerequisites and program requirements, registration platforms provide schedules, and university policy pages explain deadlines and restrictions. Although these sources contain important information, students often must combine them manually to answer a single question, such as whether a proposed course combination fits their schedule or contributes to graduation requirements.

General-purpose conversational AI systems offer a more flexible way to ask questions, but their responses may not reflect an individual student's academic record or the latest institutional requirements. An answer that sounds convincing can be misleading when it overlooks a prerequisite, registration hold, or distinction between earned and planned credits.

InterfaceDNA explores an alternative approach: a task-oriented academic interface that combines natural-language understanding with deterministic policy checks and structured university data. Instead of relying on the language model to make academic decisions, the system uses it to identify the student's intent and generates a personalized interface that presents rule-based results, evidence, warnings, and uncertainty.

The project makes three principal contributions. First, it demonstrates an architecture that separates generative interpretation from deterministic academic decision logic. Second, it integrates synthetic student records with university course and policy information to support personalized planning without exposing real student data. Third, it develops an evaluation framework for comparing the system with conversational AI and official university websites on task accuracy, efficiency, usability, and trust.

The central research question is whether a task-specific, evidence-grounded interface can improve academic information access while communicating its limitations more clearly than conventional alternatives.

## 2. Related Work

### 2.1 Adaptive and Generative User Interfaces

Adaptive user interfaces have long been studied as a way to reduce interaction effort and accommodate different user needs. Gajos and Weld (2004) introduced SUPPLE, which automatically generates interfaces by optimizing layouts for device constraints and anticipated user interactions. Later, Gajos et al. (2006) investigated alternative adaptation strategies through controlled experiments, demonstrating that interface design choices influence task performance and user satisfaction.

More recently, Chen et al. (2026) proposed generative interfaces that translate natural-language requests into interactive, task-specific interfaces rather than conventional conversational responses. Their evaluation reported improvements in user preference compared with chat-based interfaces, illustrating the potential of adapting interface structure to user goals.

InterfaceDNA applies this broader design principle to university advising. Rather than requiring students to navigate separate catalog pages, registration tools, and policy documents, it presents academic information in task-specific views, including scheduling calendars, degree-progress summaries, and structured eligibility checks. Unlike unconstrained generative-interface systems, however, InterfaceDNA uses predefined components and deterministic rules to control which academic conclusions can be displayed.

### 2.2 Language-Guided Web Agents

Research on autonomous web agents demonstrates the potential of natural-language interaction while revealing substantial reliability challenges.

Deng et al. (2023) introduced Mind2Web, a dataset of more than 2,000 tasks spanning 137 websites and 31 domains. Their work highlighted the difficulty of generalizing language-guided actions across diverse real-world interfaces.

Zhou et al. (2024) developed WebArena, a reproducible benchmark using functional websites. Their best evaluated GPT-4-based agent achieved a 14.41% end-to-end task-success rate, compared with 78.24% human performance, demonstrating the challenges of reliable multi-step task execution.

He et al. (2024) introduced WebVoyager, a multimodal agent evaluated on real websites, reporting 59.1% task success in its benchmark. Drouin et al. (2024) similarly developed WorkArena to evaluate agents performing common enterprise software tasks, identifying significant limitations in existing approaches.

These studies motivate InterfaceDNA's emphasis on verifiable outcomes rather than unrestricted autonomous execution. Instead of allowing a language model to navigate university systems and independently perform consequential actions, InterfaceDNA uses language understanding to select a workflow and deterministic software to evaluate its academic implications.

### 2.3 Human-AI Interaction and Trust

Amershi et al. (2019) proposed 18 guidelines for human-AI interaction, addressing system capabilities, communication of uncertainty, error recovery, and appropriate user control. Their work emphasizes that an AI system's usefulness depends not only on its predictions but also on how users understand and respond to its behavior.

These principles inform InterfaceDNA's design decisions. The interface distinguishes verified information from warnings, blocking conditions, and unresolved requirements. It provides citations alongside academic-policy explanations and requires confirmation before recording supported simulated actions.

### 2.4 Research Gap

Existing work provides foundations for adaptive interfaces, language-guided agents, and human-AI interaction. However, these studies do not directly establish how a source-grounded, task-specific interface performs in personalized university academic-planning scenarios.

InterfaceDNA investigates this narrower context by combining natural-language interpretation, synthetic academic records, deterministic policy checks, and task-oriented visualizations. Its evaluation is designed to examine accuracy, efficiency, usability, and trust relative to conventional chat assistance and official university websites.

## 3. Methodology

### 3.1 System Design

InterfaceDNA is a task-oriented academic assistance system that transforms students' natural-language requests into personalized, evidence-backed interfaces. It supports registration planning, graduation checks, registration holds, course exploration, academic-policy questions, and course-to-career alignment.

The system follows a central principle: **the language model interprets the request, while deterministic rules evaluate its academic consequences**. This separation reduces reliance on unsupported model-generated decisions. Instead of asking an LLM to determine eligibility independently, InterfaceDNA evaluates structured student records against university policies and course requirements.

### 3.2 System Architecture

InterfaceDNA consists of a FastAPI backend (`app/server.py`), a single-page frontend (`app/index.html` and `app/assets/app.js`), an SQLite database (`app/db.py`), and structured university-source files.

![Figure 1: InterfaceDNA System Architecture](figures/architecture.png)

*Figure 1. InterfaceDNA architecture showing LLM-based intent interpretation, deterministic academic evaluation, university source data, synthetic student records, and simulated actions.*

The application processes requests through six stages:

1. **Interpretation:** The `/api/start` endpoint sends the user's goal text to Groq's hosted `openai/gpt-oss-120b` model. The model produces structured JSON identifying one of ten supported intents and relevant entities. It does not receive the student's academic record.
2. **Validation:** Extracted entities are checked against the original user request to prevent the model from introducing unsupported course codes, terms, or goals.
3. **Prechecks:** Requests involving policy overrides, unsupported hypothetical scenarios, multiple-course drops, or missing academic calendars can be stopped before evaluation.
4. **Rule evaluation:** `app/rules.py` and `app/planner.py` evaluate the request using student records and institutional sources. Results include status indicators, explanations, warnings, and citations.
5. **Confirmation:** Eligible simulated actions are rechecked before generating a receipt. Duplicate requests and cancellations are handled explicitly.
6. **Observability:** The system records request latency, intent, token usage, and related processing information. Fault injection supports controlled testing of missing records, policy conflicts, and service outages.

### 3.3 Data Sources

InterfaceDNA combines official university information with synthetic student records. Its sources include the 2026–2027 Academic Catalog, course prerequisites, degree requirements, Registrar and Senate policies, ISSS guidance, and Course Explorer section schedules.

Structured source files contain information for 378 courses and 48 policy facts. The system also includes 254 deterministically generated synthetic student profiles and ten team-defined career-goal profiles.

University information supports academic rule evaluation, while fictional student records allow reproducible testing without accessing confidential student information. The team's source-verification script checks whether stored policy quotations appear in the cited documents.

### 3.4 Registration Planner

The registration planner evaluates combinations of up to eight courses. It checks course availability, existing enrollments, registration holds, repeat-credit restrictions, prerequisites, scheduling conflicts, credit-hour requirements, and degree contributions.

Prerequisites are interpreted as combinations of required courses and permitted alternatives. Requirements that cannot be confirmed from available records, including instructor permission or standing restrictions, are marked as unverified.

For scheduling, a backtracking algorithm searches for compatible lecture, laboratory, and discussion sections. It compares meeting days, times, parts of term, and section restrictions to identify a non-overlapping timetable.

The planner also estimates degree contributions and course relevance to career goals. Career recommendations use team-defined topic matching and are presented as guidance rather than official academic or professional determinations.

### 3.5 User Interface

The interface guides students through selecting a student profile, choosing a service, describing a goal, reviewing personalized results, and confirming eligible simulated actions.

Academic checks are grouped by consequence, including blocking conditions, warnings, unverified requirements, and verified information. Source citations accompany relevant explanations.

Registration-planning results additionally include a weekly calendar and degree-contribution summary. A rules-only planning interface allows users to evaluate proposed courses without invoking the language model.

### 3.6 Technical Verification

The project includes 65 automated tests covering API workflows, prerequisite parsing, schedule conflicts, entity validation, simulated transactions, and failure handling. All 65 tests passed during Checkpoint 4 preparation.

The team also performed 12 application dry runs across registration planning, degree contribution, registration holds, and course-to-career fit. These checks identified limitations involving prerequisites still in progress, unofficial degree estimates, and program-specific wording.

A separate 42-case intent-evaluation script is available for measuring language-model classification performance. Its results should be distinguished from automated test outcomes and real participant-study measurements.

## 4. Evaluation Design

### 4.1 Research Objectives

InterfaceDNA was designed to help students access personalized, source-grounded academic information through natural-language interactions. The evaluation examines whether this approach improves the accuracy, efficiency, usability, and perceived trustworthiness of academic advising tasks compared with general-purpose AI assistance and conventional university resources.

Three research questions guide the study:

- **RQ1:** How does InterfaceDNA compare with ChatGPT and university websites in task success and unsupported factual claims?
- **RQ2:** Does InterfaceDNA reduce task completion time while maintaining accurate, evidence-supported answers?
- **RQ3:** How do participants perceive the usability, trustworthiness, usefulness, and clarity of each method?

The evaluation emphasizes measurable behavior rather than assuming that personalization or AI integration necessarily produces better outcomes.

### 4.2 Study Design and Baselines

The team designed a within-subjects comparative evaluation in which each participant uses three methods:

**InterfaceDNA (I):** The developed application, combining natural-language interpretation, deterministic academic rules, synthetic student records, and university-source citations.

**ChatGPT (C):** A general-purpose conversational AI assistant given equivalent academic tasks, relevant synthetic student information, and the permitted source-link appendix.

**University Websites (W):** Official resources such as Course Explorer, the Academic Catalog, and Registrar guidance. Synthetic student records are supplied separately to support equivalent task interpretation.

A within-subjects design allows each participant to experience all three methods and provides paired observations for comparison. To reduce order effects, the protocol specifies six counterbalanced condition sequences: ICW, IWC, CIW, CWI, WIC, and WCI.

The planned study targets approximately eight to ten adult student volunteers recruited voluntarily. Participants receive anonymous identifiers, and the evaluation uses fictional academic records rather than actual student accounts. Because the sample is small and potentially convenience-based, findings will be interpreted as exploratory rather than representative of the broader university population.

### 4.3 Task Battery and Study Procedure

The evaluation includes four academic task categories, each containing three parallel variants, producing twelve scenarios.

**T1 — Registration Planning:** Determine whether selected courses can fit into a proposed schedule while considering prerequisites, repeated courses, holds, and unverified seat availability.

**T2 — Degree Contribution:** Identify how a course contributes to a student's academic program while distinguishing completed credits from current or future enrollment.

**T3 — Registration Holds:** Identify restrictions affecting a synthetic student record, explain their implications, and identify appropriate next steps without claiming that a hold has been resolved.

**T4 — Course and Career Fit:** Evaluate whether course content supports a career goal while distinguishing verified course information from team-defined matching recommendations.

The team performed application dry runs for all twelve variants and checked relevant details against the local synthetic database and course-source files. These checks identified cases in which prerequisites depended on courses still in progress and academic conclusions required additional qualification.

The scenarios are documented in `docs/study_materials/tasks.md`, with provisional scoring information in `data/variant_answer_key.csv`. Official-source verification remains necessary before the reference answers can be treated as finalized.

Under the planned study procedure, each participant completes four tasks per condition, resulting in twelve task attempts. Each task has a maximum duration of five minutes. Participants provide a final answer and confidence rating, then complete usability and trust questionnaires after each condition.

A brief semistructured interview follows the tasks. A preliminary pilot is intended to identify confusing instructions, technical difficulties, and differences in scenario complexity before the main evaluation.

### 4.4 Quantitative Metrics

The study combines objective task measurements with participant-reported assessments.

**Task success rate** measures whether a response satisfies predefined criteria based on the reference answer and available evidence. Incorrect and partially correct responses are recorded to support error analysis.

**Time-on-task** measures the duration, in seconds, required to complete each scenario, with a five-minute maximum.

**Unsupported claims** capture statements that lack adequate source support, including incorrect prerequisite conclusions, invented registration procedures, or unsupported graduation claims.

**System Usability Scale (SUS)** evaluates usability through ten five-point questionnaire items, producing a standardized score between 0 and 100.

**UMUX-Lite** provides a shorter two-item assessment of perceived usefulness and ease of use, using seven-point responses.

Additional five-point Likert ratings measure trust, usefulness, and participant confidence.

These measures distinguish perceived reliability from factual correctness. A system might be considered trustworthy by participants while still presenting inaccurate academic conclusions, making both behavioral and subjective measurements important.

### 4.5 Qualitative Evaluation and Analysis

The qualitative evaluation uses participant interviews and anonymized observation notes to identify recurring patterns related to transparency, navigation effort, academic uncertainty, and the usefulness of personalized guidance.

Comments will be categorized into descriptive themes supported by actual observations. Analysis will include favorable and unfavorable experiences, such as situations where InterfaceDNA simplifies a complex task or where conventional university resources provide clearer information.

Quantitative analysis will summarize success proportions, task completion times, unsupported claims, usability scores, and satisfaction ratings for each condition. Where sufficient observations are available, participant-level paired comparisons may be explored. Given the limited sample size, the analysis will emphasize descriptive patterns, uncertainty, and practical significance rather than strong generalizations.

### 4.6 Ethics and Validity

The study uses synthetic records, anonymous participant identifiers, and simulated actions; participants are instructed not to enter real credentials or private records. Convenience sampling, interface familiarity, and learning effects threaten validity despite counterbalanced condition order. Scenario difficulty is not fully equivalent: T3-C has one active hold, whereas T3-A and T3-B have two. These factors will be disclosed when interpreting results. Automated tests, structured role-play responses, and actual participant evidence will be reported separately.

## 5. Results and Discussion

### 5.1 Technical Validation and Scenario Testing

InterfaceDNA underwent automated testing and scenario-based validation to evaluate the reliability of its academic planning workflows. The automated test suite contained 65 tests covering API behavior, course planning, prerequisite interpretation, schedule conflicts, entity validation, simulated confirmations, duplicate requests, and failure handling. All 65 tests passed in the final local test run.

The team also conducted 12 application dry runs across four academic task categories: registration planning, degree contribution, registration holds, and course-to-career fit. Each task category included three variants using synthetic student records. These tests examined the information presented by InterfaceDNA and compared selected claims against its underlying database and stored academic-source data.

The scenario checks identified several limitations. In registration-planning tasks, prerequisites were sometimes reported positively even when they depended on successful completion of courses still in progress. Degree-progress outputs also required careful interpretation because registration or enrollment does not establish earned credit.

Testing additionally revealed misleading program-specific wording for a Computer Science MCS student. The application initially described a 24-CS-hour requirement as belonging to the School of Information Sciences. The team corrected this labeling issue, reran the automated tests, and confirmed the updated wording through a browser retest.

These findings demonstrate the value of testing not only whether an application produces an output, but also whether its language accurately represents the strength and limitations of the underlying evidence.

However, successful automated tests and scenario dry runs do not establish comparative usability, task efficiency, or effectiveness with actual users.

### 5.2 Exploratory Qualitative Analysis

To explore potential usability and trust concerns before interpreting participant-study results, the team developed a structured role-play response set comprising ten fictional student profiles (P01–P10). Each profile addressed eight semistructured interview questions related to academic planning and the comparison of InterfaceDNA, ChatGPT, and university websites.

Responses were analyzed through an initial thematic coding pass. The analysis identified recurring issues involving source credibility, scheduling clarity, uncertainty communication, academic progress, and appropriate reliance on official university resources.

Because the responses were constructed through role-play rather than collected from recruited participants, these themes represent **exploratory design hypotheses**, not observed user preferences or independently validated interview findings.

### 5.3 Source Transparency and Trust

The role-play responses suggested that citations could help students evaluate academic claims but may create misplaced confidence if a cited passage does not support the conclusion. University-sourced prerequisites and course descriptions should remain visibly distinct from InterfaceDNA's team-defined career-fit interpretation. These are design hypotheses, not measured participant preferences.

### 5.4 Registration Planning and Uncertainty

The proposed calendar consolidates course meetings but cannot establish linked-section completeness, seat availability, or registration success. This concern aligned with actual dry runs: in-progress prerequisites lacked final grades, so eligibility was conditional rather than proven. Future status labels should separate completed, in-progress, and unverified requirements.

### 5.5 Degree Progress and Career Guidance

The role-play analysis also raised concerns about estimated degree hours and recommendations. Future registrations do not count as earned credits, repeat-credit rules may apply, and the app is not an official degree audit. Career relevance is heuristic guidance, not a verified outcome.

### 5.6 Design Implications

Priorities are clearer prerequisite states, separate earned/in-progress/planned credit totals, conspicuous seat and section-linkage uncertainty, and direct citations for individual claims. Such changes would improve interpretability without overstating the application's authority.

### 5.7 Empirical Comparison Results

**Pending actual participant or benchmark measurements.** The planned comparison will report task success, completion time, unsupported claims, SUS/UMUX-Lite scores, and trust for InterfaceDNA, ChatGPT, and official university websites. Until those observations are collected and verified, no claim of comparative improvement is justified.

### 5.8 Discussion

InterfaceDNA's technical checks demonstrate integrated rule evaluation and source-linked explanations, not superiority over ChatGPT or university websites. The dry runs exposed cases where apparently confident answers needed qualification. Real participant observations are required before claiming improvements in accuracy, speed, usability, or trust.

## 6. Limitations and Ethics

InterfaceDNA is an academic planning aid, not an official advising, degree-audit, or registration service. Its university-source coverage is incomplete and subject to change. Synthetic records omit substitutions, petitions, and exceptional academic histories. Non-overlapping schedules do not guarantee open seats, eligible linked sections, or successful registration. Rule-based checks reduce unsupported claims, but model intent errors, prerequisite ambiguity, and incomplete source data remain possible. Career-fit matching reflects team-defined keywords rather than professional qualification.

Synthetic records and simulated confirmations avoid processing real student accounts or modifying university systems. A production deployment with real records would require institutional authorization, authentication, access controls, privacy safeguards, and careful review of consequential decisions. The planned small volunteer study limits generalizability; condition familiarity, order effects, and unequal scenario difficulty may influence results. Role-play analysis is exploratory and must never be reported as actual participant testimony.

## 7. Conclusion

InterfaceDNA combines natural-language intent recognition with deterministic academic rules and evidence-linked, task-specific interfaces. Its 65 automated tests and 12 dry runs supported core workflows while revealing risks around conditional prerequisites, planned credits, and misleading degree wording. The central engineering lesson is that useful academic AI must communicate both evidence and uncertainty. Future work includes wider university-source coverage, more reliable degree checks, authorized data integration, and larger real-user evaluations. Comparative effectiveness remains unproven until empirical measurements are available.

## References

Amershi, S., Weld, D., Vorvoreanu, M., Fourney, A., Nushi, B., Collisson, P., Suh, J., Iqbal, S., Bennett, P. N., Inkpen, K., Teevan, J., Kikin-Gil, R., & Horvitz, E. (2019). Guidelines for human-AI interaction. *Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems*, 1–13. https://doi.org/10.1145/3290605.3300233

Chen, J., Zhang, Y., Zhang, Y., Shao, Y., & Yang, D. (2026). Generative interfaces for language models. In *Findings of the Association for Computational Linguistics: ACL 2026* (pp. 1499–1519). Association for Computational Linguistics. https://doi.org/10.18653/v1/2026.findings-acl.74

Deng, X., Gu, Y., Zheng, B., Chen, S., Stevens, S., Wang, B., Sun, H., & Su, Y. (2023). Mind2Web: Towards a generalist agent for the web. *Advances in Neural Information Processing Systems, 36*, 28091–28114. https://proceedings.neurips.cc/paper_files/paper/2023/hash/5950bf290a1570ea401bf98882128160-Abstract-Datasets_and_Benchmarks.html

Drouin, A., Gasse, M., Caccia, M., Laradji, I. H., Del Verme, M., Marty, T., Vazquez, D., Chapados, N., & Lacoste, A. (2024). WorkArena: How capable are web agents at solving common knowledge work tasks? *Proceedings of Machine Learning Research, 235*, 11642–11662. https://proceedings.mlr.press/v235/drouin24a.html

Gajos, K., Czerwinski, M., Tan, D. S., & Weld, D. S. (2006). Exploring the design space for adaptive graphical user interfaces. In *Proceedings of the Working Conference on Advanced Visual Interfaces* (pp. 201–208). Association for Computing Machinery. https://doi.org/10.1145/1133265.1133306

Gajos, K., & Weld, D. S. (2004). SUPPLE: Automatically generating user interfaces. In *Proceedings of the 9th International Conference on Intelligent User Interfaces* (pp. 93–100). Association for Computing Machinery. https://doi.org/10.1145/964442.964461

He, H., Yao, W., Ma, K., Yu, W., Dai, Y., Zhang, H., Lan, Z., & Yu, D. (2024). WebVoyager: Building an end-to-end web agent with large multimodal models. In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)* (pp. 6864–6890). Association for Computational Linguistics. https://aclanthology.org/2024.acl-long.371/

Zhou, S., Xu, F. F., Zhu, H., Zhou, X., Lo, R., Sridhar, A., Cheng, X., Ou, T., Bisk, Y., Fried, D., Alon, U., & Neubig, G. (2024). WebArena: A realistic web environment for building autonomous agents. *International Conference on Learning Representations*. https://proceedings.iclr.cc/paper_files/paper/2024/hash/4410c0711e9154a7a2d26f9b3816d1ef-Abstract-Conference.html

## Appendices

- **Appendix A — Model prompt:** [`app/prompts/system.txt`](../app/prompts/system.txt)
- **Appendix B — Study protocol and consent:** [`study_materials/protocol.md`](study_materials/protocol.md); [`study_materials/consent_form.md`](study_materials/consent_form.md)
- **Appendix C — Tasks and provisional answer key:** [`study_materials/tasks.md`](study_materials/tasks.md); [`study_materials/data/variant_answer_key.csv`](study_materials/data/variant_answer_key.csv)
- **Appendix D — Questionnaires and interviews:** [`study_materials/questionnaires.md`](study_materials/questionnaires.md); [`study_materials/interview_questions.md`](study_materials/interview_questions.md)


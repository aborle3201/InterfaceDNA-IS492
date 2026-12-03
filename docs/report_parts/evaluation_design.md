# 4. Evaluation Design

## 4.1 Evaluation Objectives

The evaluation of InterfaceDNA is designed to examine whether a context-aware, source-grounded academic advising interface can help students complete common university-related tasks more accurately, efficiently, and confidently than existing alternatives. While general-purpose conversational AI tools provide flexible natural-language assistance, their responses may lack access to individual academic records or may not consistently distinguish verified university requirements from inferred guidance. Traditional university websites, meanwhile, provide authoritative information but often require students to navigate multiple pages and interpret academic policies independently.

To investigate these differences, the team designed a comparative user study involving three methods: InterfaceDNA, ChatGPT, and conventional university information resources. The evaluation focuses on both measurable task performance and participants' perceptions of the experience. Rather than assuming that a more personalized interface necessarily leads to better outcomes, the study seeks to identify where InterfaceDNA provides meaningful advantages, where conventional resources remain more reliable, and which limitations continue to affect users' trust and decision-making.

The evaluation addresses three research questions:

- **RQ1:** How does InterfaceDNA compare with ChatGPT and university websites in terms of task success and unsupported factual claims?
- **RQ2:** Does InterfaceDNA reduce the time required to complete academic advising tasks while maintaining accurate, evidence-supported responses?
- **RQ3:** How do participants perceive the usability, trustworthiness, usefulness, and clarity of the three methods?

These questions support an evidence-based assessment of InterfaceDNA's effectiveness rather than relying exclusively on feature demonstrations or subjective impressions.

## 4.2 Research Design and Comparison Conditions

The team adopted a within-subjects comparative study design in which each participant interacts with all three methods. This approach enables direct comparisons across methods while reducing variation caused by individual differences in academic familiarity, technical confidence, and information-searching experience.

The three evaluation conditions are:

**InterfaceDNA (I):** Participants use the developed application to complete academic advising scenarios involving course planning, degree contribution, registration restrictions, and career-related course selection. The interface combines synthetic student records with university-source information and rule-based verification.

**ChatGPT (C):** Participants use a general-purpose conversational AI system to answer equivalent questions. Relevant synthetic student information and the same permitted source-link appendix are provided, allowing the evaluation to examine how general AI assistance performs without InterfaceDNA's integrated student-record and verification workflow.

**University Websites (W):** Participants use conventional university resources, including Course Explorer, the Academic Catalog, and applicable Registrar guidance. Synthetic student information is supplied separately so participants can interpret official information in the context of each fictional academic scenario.

To reduce potential learning and ordering effects, the protocol specifies counterbalanced condition sequences: ICW, IWC, CIW, CWI, WIC, and WCI. These sequences distribute the three methods across different presentation orders. Task variants are also rotated so that participants complete comparable academic problems without receiving exactly the same scenario repeatedly.

The study uses synthetic student records rather than actual student accounts. Consequently, the evaluation measures the quality of simulated advising assistance and information interpretation, not the successful execution of transactions in university registration systems.

## 4.3 Participants and Recruitment

The planned evaluation targets approximately eight to ten adult student volunteers, preferably with varying levels of familiarity with university course registration and academic information resources. Participants will be recruited voluntarily, without academic credit or pressure to participate.

Each participant will receive an anonymous identifier, such as P01 or P02, for recording study measurements and questionnaire responses. The research materials are designed to avoid collecting personally identifiable information, actual transcripts, university login credentials, or confidential academic records.

The relatively small participant sample is appropriate for an exploratory course-project evaluation intended to identify usability patterns and recurring technical limitations. However, the sample size will not support broad generalizations about the entire university student population. The findings will therefore be interpreted as preliminary evidence of comparative performance and user experience.

## 4.4 Task Design and Scenario Validation

The task battery comprises four categories representing common situations in academic advising and course planning. Each category includes three parallel variants, producing twelve distinct task scenarios.

**Task 1 — Registration Planning:** Participants assess whether selected courses can fit into a proposed timetable and consider additional requirements such as prerequisites, repeated courses, registration holds, and unavailable seat information.

**Task 2 — Degree Contribution:** Participants determine how a selected course contributes to a student's academic program, distinguish completed coursework from current or future enrollment, and recognize the limitations of estimated degree progress.

**Task 3 — Registration Holds:** Participants identify active restrictions in a fictional student record, explain their potential implications, and determine appropriate next steps without assuming that an academic hold has been resolved.

**Task 4 — Course and Career Fit:** Participants evaluate whether course content aligns with a stated career goal while distinguishing documented academic information from heuristic career-related recommendations.

The variants use specified synthetic student profiles, including Alex, Maya, Wei, Jordan, Mohammed, Ibrahim, and Sam, along with corresponding courses and academic circumstances. The scenarios were designed to require more than simple information retrieval: successful answers must account for relevant source evidence and explicitly acknowledge uncertainty when the available information does not justify a definitive conclusion.

As part of study preparation, the team reviewed all twelve variants using the project's local synthetic database, course catalog data, degree requirements, and Spring 2027 section information. This review confirmed the presence of the relevant records and identified cases requiring qualified interpretations, particularly where prerequisites depend on coursework still in progress.

These local consistency checks do not constitute independent verification of every underlying university policy. Accordingly, official-source confirmation and final scoring-key validation remain prerequisites for administering the finalized study.

## 4.5 Study Procedure

The planned procedure begins with a participant introduction explaining the study's purpose, voluntary nature, use of fictional student information, and data-handling practices. Applicable consent requirements will be addressed before any participant measurements are collected.

Participants will then complete a short pre-study assessment of their familiarity with university registration systems. Each participant will be assigned one of the counterbalanced method sequences and will complete four academic tasks under each condition, resulting in twelve tasks across the study.

The maximum permitted time for each task is five minutes. Timing begins when the participant starts working on the task and ends when they provide their final answer or reach the time limit. The facilitator will record task outcomes without providing corrective hints during the timed portion.

After each task, participants will rate their confidence in their response. After completing each method, they will complete standardized usability questions and additional ratings related to trust and usefulness.

Following the three conditions, participants will participate in a brief semistructured interview focusing on the strengths, weaknesses, confusing interactions, and perceived credibility of each method.

A preliminary pilot session is planned to evaluate the clarity of instructions, task difficulty, timing feasibility, and technical readiness. Any adjustments identified during the pilot will be documented before the main evaluation.

## 4.6 Quantitative Evaluation Metrics

The evaluation includes several complementary quantitative measures.

**Task Success Rate:** Each response is evaluated against predefined success criteria derived from the task answer key and supporting source information. A binary success score indicates whether the required criteria were satisfied. Partial or incorrect responses will also be documented to support interpretation.

**Time-on-Task:** Completion time is measured in seconds, with a maximum observation period of 300 seconds per task. This metric helps evaluate whether the interface reduces the effort required to locate and interpret relevant academic information.

**Unsupported Claims and Errors:** The study records statements that are not adequately supported by the available sources, as well as mistakes involving prerequisites, degree requirements, registration restrictions, or simulated university actions.

**System Usability Scale (SUS):** The ten-item SUS instrument measures perceived usability using a five-point response scale. Standard SUS scoring produces an overall score between 0 and 100, providing a consistent measure for comparisons across the three methods.

**UMUX-Lite:** Two questions measure whether each method meets participant needs and is easy to use. Responses are collected on a seven-point scale, with raw results retained for transparent reporting.

**Trust, Usefulness, and Confidence:** Additional five-point ratings capture participants' perceived reliability of the information, the practical value of each method, and their confidence in completed tasks.

Together, these measures allow the evaluation to distinguish perceived usability from actual task accuracy. For example, a method may receive favorable trust ratings while still producing unsupported academic claims, highlighting the importance of considering behavioral evidence alongside subjective responses.

## 4.7 Qualitative Evaluation

Quantitative measurements alone may not explain why participants prefer a particular method or experience difficulty completing specific tasks. Therefore, the study includes semistructured interviews and anonymized observational notes.

The qualitative analysis will examine recurring patterns related to information transparency, confidence in academic recommendations, navigation effort, interpretation of prerequisites, and the perceived value of personalized guidance.

The team will review participant comments and organize them into descriptive themes supported by actual observations. Both positive and negative experiences will be retained, including situations where InterfaceDNA introduces unnecessary complexity or where university websites provide clearer evidence.

The qualitative findings will be used to interpret the quantitative results and identify opportunities for further improvement. The analysis will avoid treating isolated participant comments as representative of the broader student population.

## 4.8 Analysis Strategy

Following data collection, the team will organize anonymized task records and questionnaire responses into structured datasets. For each evaluation condition, the analysis will summarize successful tasks, completion times, unsupported claims, usability scores, and participant ratings.

Descriptive statistics will include task success proportions, medians and interquartile ranges for time-on-task, and appropriate summaries of questionnaire responses. Participant-level paired comparisons will be used to investigate differences among the three conditions.

Where the data permits, exploratory statistical procedures appropriate for related observations may be considered. Given the limited sample size, the analysis will emphasize effect patterns, uncertainty, and practical interpretation rather than strong claims of statistical significance.

Qualitative interview findings will be synthesized alongside these metrics to develop a balanced understanding of the strengths and limitations of InterfaceDNA.

## 4.9 Ethical Considerations and Evaluation Limitations

The evaluation incorporates several precautions intended to reduce privacy and reliability risks. All academic profiles are synthetic, registration-related actions are simulated, and participants are instructed not to enter personal university information into any evaluated tool. Study records are associated with anonymous identifiers, and identifiable consent materials are kept separate from analysis datasets.

The team will distinguish university-source information from model-generated interpretations, particularly in cases involving academic eligibility or career guidance. The protocol also recognizes the potential for incorrect or overconfident responses from generative AI systems.

Several limitations are anticipated. The small and potentially convenience-based participant sample may introduce selection bias. Differences in prior familiarity with ChatGPT or university websites could influence task outcomes, and the use of fictional records may not fully represent the complexities of real academic advising.

Additionally, external service availability, variation in AI-generated responses, and differences in website navigation may affect observed performance. These factors will be recorded where relevant and considered when interpreting results.

Overall, the evaluation is designed to provide a transparent, reproducible, and appropriately qualified assessment of InterfaceDNA's ability to support academic decision-making. Final conclusions will be based on observed participant performance and documented evidence rather than assumptions about the application's effectiveness.
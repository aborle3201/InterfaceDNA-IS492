
# Qualitative Evaluation Results and Discussion

## 1. Overview

The qualitative component of the InterfaceDNA evaluation examines student perspectives on AI-assisted academic advising and course planning. The analysis draws on interviews with ten participants (P01–P10), each responding to eight semistructured interview questions developed for the project.

The interview framework compares InterfaceDNA with ChatGPT and official university resources, including Course Explorer, the Academic Catalog, and registration guidance. It focuses on how these approaches support academic planning tasks involving course scheduling, prerequisite eligibility, degree contribution, registration holds, and career-related recommendations.

The interviews were conducted as part of the project's user evaluation to better understand participants' experiences, preferences, concerns, and expectations when using different approaches to academic planning. The analysis identifies recurring themes across participant responses and examines how these findings can inform further improvements to InterfaceDNA.

The qualitative findings complement the project's quantitative evaluation by providing additional context about how participants interpret system outputs, establish trust in academic information, and respond to uncertainty during decision-making.

## 2. Qualitative Analysis Approach

The interview responses were analyzed using a thematic coding approach to identify recurring patterns, differences in preferences, perceived usability challenges, and suggestions for improving InterfaceDNA.

Each participant's responses were reviewed in relation to the corresponding interview question and assigned relevant thematic codes. A codebook was developed to maintain consistency across topics such as source credibility, usability, registration planning, uncertainty communication, degree contribution, and high-stakes decision-making.

The analysis considered both favorable assessments and critical observations. Particular attention was given to responses that identified limitations in the application, raised concerns about the reliability of academic information, or expressed a preference for alternative information sources.

The coding process involved an initial review of the interview responses, identification of recurring concepts, and organization of these concepts into broader themes. Participant identifiers (P01–P10) were used throughout the analysis to preserve anonymity while maintaining traceability between the reported findings and the underlying interview records.

The initial coding was conducted as a single review pass. Consequently, the resulting themes are descriptive and interpretive rather than statistically validated measures of participant behavior. Nevertheless, they provide useful qualitative insights into participant expectations and the design considerations relevant to AI-assisted academic advising systems.

## 3. Major Qualitative Themes

### 3.1 Task-Dependent Preferences Across Academic Planning Methods

A prominent pattern across the interviews was that participants' preferences differed according to the type of academic planning task.

InterfaceDNA was frequently described as useful for registration planning because it combines student-specific academic information with visual schedules and relevant restrictions. Participants P01, P06, P08, and P10 identified the integrated presentation as particularly helpful when evaluating multiple courses or interpreting requirements in the context of an individual student record.

ChatGPT was viewed more favorably for conversational explanations and exploratory questions. P04 particularly emphasized the convenience of asking follow-up questions while exploring relationships between courses and career goals. P05 similarly valued the ability to obtain simpler explanations when academic terminology became difficult to understand.

Official university websites remained important for accessing authoritative course descriptions, prerequisite rules, and registration information. P03 and P09 expressed stronger preferences for these sources when accuracy and institutional authority were their primary considerations.

These findings suggest that students do not necessarily consider one approach superior across every academic task. Instead, their preferences depend on the nature of the decision, the information required, and the level of verification involved.

InterfaceDNA's potential advantage therefore lies in integrating academic information and supporting structured planning rather than replacing either conversational AI or official university resources.

### 3.2 Source Transparency and Information Credibility

Source credibility emerged as another important theme throughout the interviews.

Several participants indicated that the visibility of official sources supported confidence in InterfaceDNA's explanations. However, participants also distinguished between simply displaying a citation and ensuring that the cited information accurately supports the corresponding conclusion.

P01 emphasized the importance of verifying the academic year, course identifier, and nature of the cited information. P03 highlighted the need to distinguish current university requirements from historical or stored course-section information. P06 valued the separation of official course facts from the application's career-matching recommendations.

P09 presented a more cautious perspective, emphasizing that a citation should directly substantiate the claim beside it rather than merely create an appearance of credibility.

Taken together, these responses suggest that source transparency should involve more than displaying references. Participants valued information that could be traced back to relevant and authoritative university sources.

InterfaceDNA would therefore benefit from clearly distinguishing institutional facts, student-record information, deterministic checks, and recommendations generated through the application's team-defined career-matching approach.

This distinction is particularly important because users may interpret a source-backed recommendation as an official academic determination unless the scope of that recommendation is communicated clearly.

### 3.3 Registration Planning and Visual Schedule Clarity

The visual registration calendar was consistently identified as a useful feature of InterfaceDNA.

P01 and P02 described the value of seeing course meeting times in a combined weekly layout, particularly when determining whether two classes could fit into a proposed schedule. P06 appreciated the readability of the timetable, while P08 emphasized the clarity of visualizing overlapping and non-overlapping class meetings.

These responses suggest that visual schedule representations can reduce the effort required to interpret course meeting information that would otherwise be distributed across multiple tables or university webpages.

Despite these advantages, several limitations were identified.

P03, P08, and P09 raised concerns about the representation of linked lecture, discussion, and laboratory components. A conflict-free arrangement of visible meeting blocks does not necessarily establish that the student has selected every required section.

P05 identified challenges with viewing detailed information on a narrower screen, while P04 and P10 suggested that comparing alternative schedule combinations could be easier.

Another recurring concern was the distinction between a proposed timetable and an actual registration outcome. P02 and P10 noted that a visually complete schedule could be mistaken for confirmation of available seats.

The resulting design implication is that scheduling visualization should be accompanied by concise explanations of what has been checked and what remains unverified.

In particular, InterfaceDNA should distinguish between identifying a schedule without visible conflicts and confirming that all registration conditions have been satisfied.

### 3.4 Uncertainty Communication and the Risk of Misleading Confidence

A particularly important finding involved the communication of uncertain or conditional academic information.

P01 and P08 identified potential ambiguity in prerequisite statuses when a requirement depended on successful completion of an ongoing course. A positive verification label could suggest that eligibility was fully established even when the student's final academic record remained incomplete.

Other participants highlighted similar concerns in different contexts.

P05 and P07 emphasized that identifying an active registration hold must not be confused with resolving that hold through an official university system. P03 and P09 questioned the apparent precision of estimated remaining degree hours when the application does not perform a complete official degree audit.

These observations identify a recurring design risk: information can appear more conclusive than the underlying evidence allows.

This issue is especially relevant for an academic decision-support system because students may rely on concise status labels when interpreting complex requirements.

To address this concern, InterfaceDNA could introduce more specific status categories distinguishing satisfied requirements, conditional eligibility, unavailable information, and items requiring institutional confirmation.

For example, prerequisite checks could differentiate between courses that have already been completed, courses currently in progress, and requirements that cannot be verified from the available student record.

Important qualifications should also appear near the corresponding results rather than being separated into lengthy explanatory sections.

This would allow the interface to remain accessible while communicating uncertainty more accurately.

### 3.5 Degree Contribution and Academic Progress Interpretation

Responses to the degree-contribution question indicated that participants valued information connecting individual courses with relevant academic requirements.

However, several participants identified uncertainty about how the application calculates and presents degree progress.

P01, P02, P08, and P10 emphasized the importance of distinguishing completed credits from courses currently in progress or merely planned for a future semester.

P04 questioned whether a course contributes additional progress when a requirement may already have been satisfied. P06 raised concerns regarding elective allocation and potential double counting.

P03 and P09 emphasized that simplified progress estimates should not be presented as equivalents of an official university degree audit.

These concerns suggest that effective degree-progress visualization requires transparency about calculation scope.

Students should be able to understand which academic records contribute to an estimate, which requirements are included, and which remain outside the application's verification capabilities.

A clearer distinction between earned, in-progress, and planned credits would help students interpret the information more accurately.

Additionally, brief explanations alongside progress indicators could improve understanding without requiring users to interpret complex degree-audit terminology.

Overall, participants' feedback suggests that degree-contribution visualizations are most useful when they present academic progress in an understandable manner while clearly identifying the limitations of the underlying calculations.

### 3.6 High-Stakes Academic Decisions and Official Verification

A consistent pattern across the interviews was the emphasis on official confirmation for consequential academic decisions.

Participants generally positioned InterfaceDNA as a planning and information-organizing tool rather than an institutional authority.

P01 and P07 highlighted the need to consult official advising and international-student resources when decisions involve immigration-related enrollment requirements.

P03 and P09 similarly emphasized university registration systems, academic advisors, and official policy documents.

Even participants who expressed strong preferences for InterfaceDNA's usability continued to distinguish preliminary planning guidance from final institutional approval.

These responses suggest that trustworthy AI-assisted academic advising should explicitly communicate its operational boundaries.

InterfaceDNA can help users identify relevant requirements, organize questions, and navigate supporting resources. However, the interface should avoid suggesting that it can approve enrollment, remove holds, certify graduation eligibility, or determine immigration compliance.

Instead, the application can support more informed decisions by identifying relevant information, highlighting unresolved conditions, and directing students toward the appropriate university offices or official resources.

This approach maintains the practical advantages of an integrated planning system while preserving the role of institutional authorities in consequential academic decisions.

### 3.7 Recommendations for Improving InterfaceDNA

The final interview question generated several concrete improvement proposals.

Although individual suggestions differed, they addressed three broad areas.

**First, clearer status communication:** P01 recommended distinguishing completed prerequisites from conditional requirements. P03 emphasized the need for prominent explanations that degree estimates are unofficial. P09 suggested an assumptions-and-coverage panel showing what the application evaluated and what remains outside its scope.

**Second, improved interface accessibility and information presentation:** P02 recommended explanations of unfamiliar registration terminology. P05 suggested presenting a brief summary before detailed evidence. P06 requested easier access to claim-specific supporting sources.

**Third, actionable verification support:** P07, P08, and P10 recommended consolidated checklists showing unresolved restrictions, relevant university offices, and links to official resources.

P04 also suggested contextual follow-up functionality that would allow users to ask questions about individual warnings without losing the associated evidence.

Collectively, these recommendations suggest that future improvements should focus on making the system's conclusions easier to understand, easier to verify, and more directly connected to appropriate next actions.

The feedback also highlights the importance of maintaining a balance between providing comprehensive information and avoiding unnecessary complexity in the user interface.

## 4. Discussion

The qualitative findings suggest that InterfaceDNA's central value lies in integrating student-specific academic context with source-supported explanations and structured planning tools.

Unlike a general-purpose conversational system, InterfaceDNA is designed to interpret academic questions in relation to a predefined student record. Unlike conventional university websites, it brings multiple types of academic information together within a single workflow.

This integrated approach was particularly relevant to tasks requiring users to consider several conditions simultaneously, including scheduling restrictions, prerequisites, degree requirements, and registration policies.

However, the interviews also highlighted the importance of communicating the limitations of this integration.

A useful academic planning interface must distinguish between a schedule that has no displayed time conflict and a registration that is fully permitted. Similarly, a course that may contribute to a degree category is not necessarily equivalent to earned credit or official graduation approval.

The findings therefore support a design approach in which convenience and transparency are treated as complementary requirements.

InterfaceDNA should prioritize concise summaries while preserving access to supporting information, explicit uncertainty labels, and official verification pathways.

An important implication of the interviews is that usability and trust are related but distinct aspects of the user experience. Simplifying access to academic information can improve convenience, but confidence in the system also depends on the clarity, relevance, and credibility of the evidence supporting its outputs.

The qualitative findings consequently reinforce the value of InterfaceDNA's hybrid architecture, in which AI interprets user goals while predefined rules and institutional sources support the resulting academic guidance.

At the same time, they indicate that technical safeguards must be complemented by careful interface design to ensure that students understand what the application can and cannot verify.

## 5. Practical Design Implications

Based on the interview findings, the following improvements represent reasonable priorities for future development.

**Priority 1: Improve uncertainty labeling.** Replace broad positive status labels with descriptions that distinguish confirmed requirements from conditional eligibility and incomplete verification.

**Priority 2: Introduce a consolidated registration checklist.** Present unresolved prerequisites, holds, required linked sections, seat-verification needs, and appropriate university resources in one location.

**Priority 3: Clarify academic progress calculations.** Separate completed, in-progress, and planned credits while clearly identifying the scope of unofficial degree estimates.

**Priority 4: Simplify results presentation.** Provide a concise summary of the main outcome, followed by optional detailed explanations and source evidence.

**Priority 5: Improve contextual source access.** Associate important claims with the relevant institutional source, academic term, and specific verification requirement.

These priorities focus on reducing ambiguity without sacrificing the personalized functionality that differentiates InterfaceDNA from general-purpose academic information tools.

They also provide a practical direction for future development by connecting participant feedback to specific interface and system improvements.

## 6. Limitations

The qualitative analysis is based on interviews with ten participants. While this provides useful exploratory insights into academic planning preferences and user expectations, the sample remains relatively small.

As a result, the findings should be interpreted within the context of the participants and tasks included in the evaluation rather than generalized to the broader university student population.

The study was also conducted within the scope of a course project, which may have influenced participant recruitment, the range of academic scenarios considered, and the depth of individual interviews.

Another limitation concerns the thematic coding process. The analysis was conducted through an initial single-reviewer coding pass, without a separate independent coding and reconciliation stage.

Although the codebook helped organize responses into consistent categories, additional reviewers and a formal comparison of coding decisions would strengthen the reliability of the qualitative interpretation.

The findings are also based on participants' reported experiences and perceptions. Such responses provide valuable contextual information but do not independently establish objective improvements in task accuracy, time savings, or overall system performance.

These outcomes must be evaluated through the corresponding task-completion records, independently verified answer keys, standardized usability questionnaires, and statistical analyses.

Furthermore, participants interacted with a prototype rather than an official university system. InterfaceDNA uses synthetic student records, does not perform actual university transactions, and cannot verify every academic requirement or registration condition.

These limitations may influence how participants interpret the application's usefulness, particularly for high-stakes academic decisions.

Future evaluations would benefit from a larger and more diverse participant sample, an initial pilot study, more comprehensive interview analysis, and independent qualitative coding.

Despite these limitations, the interview findings provide useful direction for refining InterfaceDNA's interface design, source presentation, and communication of uncertainty.

## 7. Conclusion

The qualitative evaluation identified several recurring themes relevant to the continued development of InterfaceDNA, including personalized academic planning, source credibility, schedule visualization, uncertainty communication, degree contribution, and official verification.

Participants' responses suggest that InterfaceDNA's most useful contribution may be its ability to organize student-specific academic information into understandable planning outputs.

The integrated approach was particularly relevant to tasks involving multiple academic requirements, where users would otherwise need to consult several university resources independently.

At the same time, the findings highlighted potential risks when preliminary recommendations, calculated estimates, or conditional requirements appear more authoritative than the available evidence supports.

The interviews also reinforced the importance of providing clear supporting sources and acknowledging the continued role of official university systems and academic advisors in consequential decisions.

Future improvements should therefore emphasize transparent status explanations, accessible information presentation, clearer degree-progress calculations, and well-defined verification steps.

Overall, the qualitative findings support the broader design principle underlying InterfaceDNA: effective AI-assisted academic guidance should combine the convenience of personalized interfaces with reliable information, appropriate safeguards, and transparent communication of uncertainty.

These findings contribute to the project's overall evaluation by identifying both the practical strengths of the current prototype and the areas requiring further refinement.

"""Career simulation task generation for PathSim (Prompt 3).

Generates 2 realistic entry-level work tasks and 3 role-specific questions
for a given career, using the shared Gemini JSON helper with a clearly
labelled sample fallback.

No scoring logic lives here — that is for the assessment phase.
"""

from __future__ import annotations

from typing import Any

from ai_helper import generate_structured_json

# ---------------------------------------------------------------------------
# JSON schema
# ---------------------------------------------------------------------------

SIMULATION_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "tasks": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "task_id":           {"type": "STRING"},
                    "title":             {"type": "STRING"},
                    "scenario":          {"type": "STRING"},
                    "instructions":      {"type": "STRING"},
                    "expected_output":   {"type": "STRING"},
                    "skills_tested":     {"type": "ARRAY", "items": {"type": "STRING"}},
                    "evaluation_criteria": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                    "difficulty": {"type": "STRING"},
                },
                "required": [
                    "task_id", "title", "scenario", "instructions",
                    "expected_output", "skills_tested",
                    "evaluation_criteria", "difficulty",
                ],
            },
        },
        "reflection_questions": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
    },
    "required": ["tasks", "reflection_questions"],
}

# ---------------------------------------------------------------------------
# Sample / demo fallback tasks — one catalogue entry per career keyword family
# ---------------------------------------------------------------------------

_SAMPLE_CATALOGUE: list[dict[str, Any]] = [
    {
        "keywords": {"data analyst", "data analysis", "data science", "analytics"},
        "tasks": [
            {
                "task_id": "DEMO-DA-01",
                "title": "Spot Data-Quality Problems in a Sales Dataset",
                "scenario": (
                    "You have been given a CSV export of 300 customer orders. "
                    "Before the team can build any report, someone needs to check "
                    "whether the data is trustworthy."
                ),
                "instructions": (
                    "Review the sample below and list every data-quality issue you notice. "
                    "For each problem write: (1) the column name, (2) what is wrong, "
                    "(3) why it matters, (4) how you would fix it.\n\n"
                    "Sample rows (CSV):\n"
                    "order_id,customer_id,order_date,revenue,region\n"
                    "1001,C042,2024-03-15,250.00,North\n"
                    "1002,C042,15-03-2024,-50.00,north\n"
                    "1003,,2024-13-01,999.99,NORTH\n"
                    "1004,C099,2024-03-20,,East\n"
                    "1005,C101,2024-03-20,0,East"
                ),
                "expected_output": (
                    "A written list of data-quality issues covering: inconsistent date formats, "
                    "negative revenue, missing customer ID, missing revenue, inconsistent region "
                    "capitalisation, and an impossible date (month 13). Each issue should include "
                    "the column name, the problem description, its business impact, and a proposed fix."
                ),
                "skills_tested": [
                    "Data inspection", "Critical thinking", "Written communication",
                    "Domain knowledge of data quality",
                ],
                "evaluation_criteria": [
                    "Identifies at least 4 of the 6 data-quality issues present",
                    "Explains why each issue matters for downstream analysis",
                    "Proposes a reasonable fix for each issue",
                    "Response is clearly structured and readable",
                ],
                "difficulty": "Beginner",
            },
            {
                "task_id": "DEMO-DA-02",
                "title": "Choose the Right Chart for a Business Question",
                "scenario": (
                    "A product manager asks: 'Which of our five product categories "
                    "drove the most revenue last quarter, and is the trend up or down?' "
                    "You have monthly revenue figures for each category."
                ),
                "instructions": (
                    "Decide which chart type (or types) you would use to answer each part "
                    "of the question. For each chart: state the type, explain what it shows, "
                    "and describe what the axes or segments would represent. "
                    "Also mention one chart you would NOT use and why."
                ),
                "expected_output": (
                    "A short written recommendation covering: a bar or pie chart for category "
                    "comparison and a line chart for the trend over time. Clear labelling of "
                    "axes, an explanation of why each chart fits the question, and a note on "
                    "one inappropriate choice (e.g. scatter plot) with reasoning."
                ),
                "skills_tested": [
                    "Data visualisation judgment", "Business communication",
                    "Understanding of chart types",
                ],
                "evaluation_criteria": [
                    "Selects appropriate chart types for each sub-question",
                    "Correctly describes what the axes or segments represent",
                    "Provides a clear reason for each chart choice",
                    "Identifies and explains at least one inappropriate chart choice",
                ],
                "difficulty": "Beginner",
            },
        ],
        "reflection_questions": [
            "What is the first thing you would check when you receive a new dataset you have never seen before?",
            "A colleague presents a bar chart where all bars are almost the same height. What follow-up questions would you ask?",
            "How would you decide whether a data problem is serious enough to stop work and report it, or minor enough to clean and continue?",
        ],
    },
    {
        "keywords": {"software developer", "backend developer", "software engineer", "backend engineer"},
        "tasks": [
            {
                "task_id": "DEMO-SD-01",
                "title": "Find the Bug in a User Login API",
                "scenario": (
                    "A junior developer pushed a login endpoint. QA reports that valid "
                    "users are getting 'Incorrect password' even when they type the right one. "
                    "Here is the relevant Python code."
                ),
                "instructions": (
                    "Read the code below, find the bug, explain what is wrong, and write "
                    "the corrected version.\n\n"
                    "```python\n"
                    "def check_password(stored_hash: str, plain_text: str) -> bool:\n"
                    "    import hashlib\n"
                    "    return hashlib.md5(stored_hash.encode()).hexdigest() == plain_text\n"
                    "```"
                ),
                "expected_output": (
                    "A clear explanation that the arguments are compared the wrong way around "
                    "(the function hashes the stored_hash instead of the plain_text, and then "
                    "compares the hash to the plain text, not to the stored hash). "
                    "A corrected version that hashes plain_text and compares it to stored_hash."
                ),
                "skills_tested": [
                    "Code reading", "Debugging", "Password-hashing concepts", "Python basics",
                ],
                "evaluation_criteria": [
                    "Correctly identifies which argument is being hashed incorrectly",
                    "Explains why this causes valid passwords to fail",
                    "Provides a corrected version of the function",
                    "Optionally notes that MD5 is not a recommended password-hashing algorithm",
                ],
                "difficulty": "Beginner",
            },
            {
                "task_id": "DEMO-SD-02",
                "title": "Explain How to Handle a Slow API Endpoint",
                "scenario": (
                    "Users complain that the /orders/history endpoint takes 8–12 seconds "
                    "to respond. The endpoint fetches all orders for a user, then loops "
                    "through each one to fetch order items from the database — one query per order."
                ),
                "instructions": (
                    "Explain in plain language: (1) what is causing the slowness, "
                    "(2) what this pattern is called, and (3) at least two concrete "
                    "ways to fix or reduce the response time."
                ),
                "expected_output": (
                    "An explanation identifying the N+1 query problem. At least two "
                    "solutions such as: joining orders and items in a single SQL query, "
                    "using an ORM eager-load, caching frequent results, or adding pagination. "
                    "Response should be clear and readable for a junior developer."
                ),
                "skills_tested": [
                    "Database query understanding", "API performance reasoning",
                    "Written technical explanation",
                ],
                "evaluation_criteria": [
                    "Correctly identifies the N+1 query pattern or equivalent explanation",
                    "Proposes at least two distinct improvement strategies",
                    "Explains clearly without excessive jargon",
                    "Response is structured and easy to follow",
                ],
                "difficulty": "Beginner",
            },
        ],
        "reflection_questions": [
            "A user reports that something 'stopped working overnight' but nothing was deployed. What is your first step?",
            "What is the difference between a bug that causes wrong output and one that causes a crash? How does that affect how urgently you treat it?",
            "You just found a security issue in someone else's code. What do you do?",
        ],
    },
    {
        "keywords": {"ux designer", "product designer", "ux/ui", "ui/ux", "ux / product designer"},
        "tasks": [
            {
                "task_id": "DEMO-UX-01",
                "title": "Spot Usability Problems in a Checkout Screen",
                "scenario": (
                    "A startup's checkout screen has 7 form fields on one page, a 'Submit' "
                    "button that is greyed out without explanation, and an error message "
                    "that says 'Invalid input' with no further detail."
                ),
                "instructions": (
                    "List every usability problem you can identify. For each one: "
                    "(1) describe the problem, (2) explain the negative impact on the user, "
                    "(3) suggest a specific improvement."
                ),
                "expected_output": (
                    "A structured list of at least 3 usability issues, each with a problem "
                    "statement, user impact, and a concrete improvement suggestion. "
                    "Issues could include: cognitive overload from too many fields, "
                    "disabled button without explanation, and an unhelpful error message."
                ),
                "skills_tested": [
                    "Heuristic evaluation", "User empathy", "Written communication",
                    "Knowledge of UX principles",
                ],
                "evaluation_criteria": [
                    "Identifies at least 3 distinct usability problems",
                    "Explains the user impact of each problem clearly",
                    "Proposes specific, actionable improvements",
                    "Response is organised and easy to read",
                ],
                "difficulty": "Beginner",
            },
            {
                "task_id": "DEMO-UX-02",
                "title": "Plan a User Interview for a Study App",
                "scenario": (
                    "The team is building a study-planner app for university students. "
                    "Before designing anything, the product designer wants to understand "
                    "how students currently manage their study schedule."
                ),
                "instructions": (
                    "Write a short user-interview plan including: "
                    "(1) the goal of the interview in one sentence, "
                    "(2) four open-ended questions you would ask, "
                    "(3) one thing you would avoid asking and why."
                ),
                "expected_output": (
                    "A clear interview plan with one goal statement, four open-ended "
                    "questions focused on current behaviour rather than feature requests, "
                    "and one example of a leading or closed question to avoid, "
                    "with reasoning."
                ),
                "skills_tested": [
                    "Research planning", "Question design", "User-centred thinking",
                ],
                "evaluation_criteria": [
                    "Interview goal is specific and focused on user behaviour",
                    "Questions are open-ended and avoid leading the participant",
                    "At least one question explores pain points or workarounds",
                    "Avoided question is correctly identified as leading or closed",
                ],
                "difficulty": "Beginner",
            },
        ],
        "reflection_questions": [
            "A user tells you they 'love the design' but usage data shows they rarely complete the main task. How do you interpret this?",
            "You have one hour before a stakeholder meeting and no time to run full user research. What lightweight method would you use?",
            "A developer says your proposed design is too complex to build in the sprint. How do you respond?",
        ],
    },
    {
        "keywords": {"machine learning", "ml engineer", "ai engineer", "data scientist"},
        "tasks": [
            {
                "task_id": "DEMO-ML-01",
                "title": "Diagnose a Poorly Performing Classification Model",
                "scenario": (
                    "A team trained a spam classifier. It achieves 95% accuracy on the "
                    "training set but only 61% on the test set. The dataset has 94% "
                    "non-spam and 6% spam emails."
                ),
                "instructions": (
                    "Explain: (1) what the numbers suggest about the model's behaviour, "
                    "(2) at least two possible causes, (3) two practical steps the team "
                    "could take to investigate or improve the situation."
                ),
                "expected_output": (
                    "An explanation identifying overfitting (large train/test gap) and "
                    "noting the class imbalance as a likely contributor. "
                    "Suggestions should include: checking per-class metrics (precision/recall), "
                    "using techniques like oversampling, undersampling, or class weights, "
                    "and reducing model complexity or adding regularisation."
                ),
                "skills_tested": [
                    "Model evaluation", "Overfitting diagnosis", "Class imbalance awareness",
                    "ML debugging",
                ],
                "evaluation_criteria": [
                    "Correctly identifies the train/test accuracy gap as overfitting",
                    "Recognises that 95% accuracy may be misleading given class imbalance",
                    "Proposes at least two concrete investigation or improvement steps",
                    "Uses appropriate ML terminology accurately",
                ],
                "difficulty": "Beginner–Intermediate",
            },
            {
                "task_id": "DEMO-ML-02",
                "title": "Explain a Feature Engineering Decision",
                "scenario": (
                    "You are building a model to predict student exam scores. "
                    "You have columns: student_id, name, date_of_birth, score, "
                    "study_hours_per_week, attendance_pct, last_exam_score."
                ),
                "instructions": (
                    "Decide which columns to use as features and which to drop. "
                    "For each decision explain why. Then suggest one new feature "
                    "you could engineer from the existing data and explain what "
                    "signal it might capture."
                ),
                "expected_output": (
                    "Drop student_id (identifier, no signal), name (text identifier), "
                    "and explain the reasoning. Keep or transform date_of_birth into an age "
                    "feature. Keep study hours, attendance, and last exam score. "
                    "Suggest one engineered feature such as 'study consistency score' "
                    "or 'score improvement from last exam', with an explanation of "
                    "what it would capture."
                ),
                "skills_tested": [
                    "Feature selection", "Domain reasoning", "Feature engineering",
                    "Understanding of leakage and identifiers",
                ],
                "evaluation_criteria": [
                    "Correctly identifies and drops identifier columns (id, name)",
                    "Provides reasoning for each kept and dropped column",
                    "Proposes a sensible engineered feature with a clear explanation",
                    "Does not propose using the target column as a feature",
                ],
                "difficulty": "Beginner–Intermediate",
            },
        ],
        "reflection_questions": [
            "Your model performs perfectly on training data but poorly in production. What are the first three things you would check?",
            "A stakeholder asks for 'the most accurate model possible'. What clarifying questions would you ask before choosing an approach?",
            "What is the difference between model accuracy and model fairness? Why does it matter?",
        ],
    },
    {
        "keywords": {"cybersecurity", "security analyst", "cloud", "infrastructure"},
        "tasks": [
            {
                "task_id": "DEMO-CS-01",
                "title": "Review a Login Activity Log for Suspicious Patterns",
                "scenario": (
                    "You receive a CSV of login events for the past 24 hours. "
                    "You notice one account had 47 failed attempts in 10 minutes "
                    "from an IP in a country the user has never logged in from, "
                    "followed by one successful login."
                ),
                "instructions": (
                    "Describe: (1) what this pattern likely indicates, (2) how serious "
                    "it is on a scale of low/medium/high with reasoning, "
                    "(3) the immediate steps you would take, and (4) one process "
                    "or control that could have prevented or detected this earlier."
                ),
                "expected_output": (
                    "An explanation identifying a likely brute-force or credential-stuffing "
                    "attack that succeeded. High severity rating. Immediate steps: lock the "
                    "account, alert the user, force password reset, review recent activity. "
                    "Prevention: rate limiting, geo-based alerts, MFA requirement."
                ),
                "skills_tested": [
                    "Log analysis", "Threat identification", "Incident response reasoning",
                    "Security controls knowledge",
                ],
                "evaluation_criteria": [
                    "Correctly identifies the attack pattern (brute force / credential stuffing)",
                    "Assigns an appropriate severity level with reasoning",
                    "Lists at least 3 concrete immediate response steps",
                    "Identifies at least one preventive control",
                ],
                "difficulty": "Beginner",
            },
            {
                "task_id": "DEMO-CS-02",
                "title": "Spot Security Risks in a Basic Cloud Configuration",
                "scenario": (
                    "A startup's cloud storage bucket contains customer data. "
                    "It is set to public read access. The admin account uses a "
                    "password with no MFA. Logs are not enabled."
                ),
                "instructions": (
                    "List the security risks you can identify. For each risk: "
                    "(1) name the risk, (2) explain the potential impact, "
                    "(3) state the fix."
                ),
                "expected_output": (
                    "At least 3 risks: (1) public bucket exposes customer data — "
                    "set to private; (2) no MFA on admin account — enable MFA; "
                    "(3) no logging means incidents cannot be detected or investigated — "
                    "enable audit logs. Optional bonus: mention principle of least privilege."
                ),
                "skills_tested": [
                    "Cloud security basics", "Risk identification", "Security controls",
                ],
                "evaluation_criteria": [
                    "Identifies the public bucket as a critical risk",
                    "Flags the missing MFA as a high-risk gap",
                    "Flags the absence of logs and explains why it matters",
                    "Proposes specific, correct fixes for each risk",
                ],
                "difficulty": "Beginner",
            },
        ],
        "reflection_questions": [
            "You discover a vulnerability in production. It is not being actively exploited yet. Who do you tell first and why?",
            "What is the difference between authentication and authorisation? Give one example of each failing.",
            "Why is 'it has never been attacked before' not a good reason to skip a security control?",
        ],
    },
    {
        "keywords": {"product manager", "business analyst", "operations analyst"},
        "tasks": [
            {
                "task_id": "DEMO-PM-01",
                "title": "Write a Feature Brief from a Vague Request",
                "scenario": (
                    "A sales team manager says: 'We need a way for reps to see which "
                    "customers haven't been contacted in 30 days.' You need to turn "
                    "this into a clear feature brief before engineering starts."
                ),
                "instructions": (
                    "Write a one-page feature brief including: (1) the problem being solved, "
                    "(2) who the user is and what they need, (3) proposed solution in "
                    "2–3 sentences, (4) one success metric, (5) one risk or open question."
                ),
                "expected_output": (
                    "A short, structured feature brief with: a clear problem statement "
                    "framed around user need, a specific user persona (sales rep), "
                    "a concise solution description (e.g. filtered customer list sorted by "
                    "last contact date), one measurable success metric, and at least one "
                    "risk or open question."
                ),
                "skills_tested": [
                    "Requirements gathering", "Written communication", "Product thinking",
                    "Stakeholder translation",
                ],
                "evaluation_criteria": [
                    "Clearly defines the problem without just restating the request",
                    "Identifies the user persona and their need",
                    "Proposes a simple, understandable solution",
                    "Includes a measurable success metric",
                    "Raises at least one open question or risk",
                ],
                "difficulty": "Beginner",
            },
            {
                "task_id": "DEMO-PM-02",
                "title": "Prioritise a Backlog of Feature Requests",
                "scenario": (
                    "You have 4 feature requests: (A) Add dark mode, (B) Fix the "
                    "checkout bug that causes 12% of transactions to fail, "
                    "(C) Add social sharing buttons, (D) Improve page-load speed "
                    "by 2 seconds. The team has capacity for 2 this sprint."
                ),
                "instructions": (
                    "Rank the 4 features in priority order. For each one explain "
                    "your reasoning using impact and effort as criteria. "
                    "State your top 2 for this sprint."
                ),
                "expected_output": (
                    "B and D ranked as top 2: B fixes a direct revenue leak (high impact, "
                    "medium effort); D improves conversion and experience (high impact). "
                    "A and C are nice-to-haves with low business impact. "
                    "Reasoning should reference user/business impact over effort."
                ),
                "skills_tested": [
                    "Prioritisation", "Business impact thinking", "Decision-making",
                ],
                "evaluation_criteria": [
                    "Places the checkout bug (B) in the top 2",
                    "Uses impact and effort reasoning explicitly",
                    "Correctly identifies cosmetic features (A, C) as lower priority",
                    "Communicates reasoning clearly",
                ],
                "difficulty": "Beginner",
            },
        ],
        "reflection_questions": [
            "A stakeholder disagrees with your prioritisation. What is your process for reaching a decision?",
            "How would you decide whether a reported user complaint reflects a widespread problem or an edge case?",
            "What is the minimum information you need before writing a feature brief?",
        ],
    },
]

_GENERIC_SAMPLE: dict[str, Any] = {
    "tasks": [
        {
            "task_id": "DEMO-GEN-01",
            "title": "Review and Improve a Professional Communication",
            "scenario": (
                "A junior team member sent the following email to a client: "
                "'Hi, just checking if you got our stuff. Let us know thx.' "
                "Your manager asks you to rewrite it."
            ),
            "instructions": (
                "Identify what is wrong with the original email, then rewrite it "
                "as a professional message that is polite, clear, and specific. "
                "Explain two changes you made and why."
            ),
            "expected_output": (
                "A rewritten email that is polite, complete, and professional, "
                "with a subject line and a clear call to action. "
                "An explanation of at least two specific improvements."
            ),
            "skills_tested": [
                "Professional written communication", "Attention to detail",
                "Client-facing etiquette",
            ],
            "evaluation_criteria": [
                "Rewritten email is polite, clear, and specific",
                "Includes a subject line and call to action",
                "Identifies at least two problems in the original",
                "Explanation of changes is clear",
            ],
            "difficulty": "Beginner",
        },
        {
            "task_id": "DEMO-GEN-02",
            "title": "Analyse and Summarise a Short Report",
            "scenario": (
                "You have been given a 1-page internal report on team performance. "
                "Your manager needs a 3-bullet executive summary before the board meeting."
            ),
            "instructions": (
                "Write a 3-bullet executive summary that captures: "
                "the main finding, the most important risk or challenge, "
                "and the recommended next step. Keep each bullet to one sentence."
            ),
            "expected_output": (
                "Three concise bullets: one for the key finding, one for the main "
                "risk, and one for the recommended action. Each bullet is one clear "
                "sentence that a non-specialist could understand."
            ),
            "skills_tested": [
                "Reading comprehension", "Written summarisation",
                "Communication for different audiences",
            ],
            "evaluation_criteria": [
                "Covers all three required elements (finding, risk, next step)",
                "Each bullet is a single clear sentence",
                "Language is accessible to a non-specialist",
                "Summary is accurate and not just copied sentences",
            ],
            "difficulty": "Beginner",
        },
    ],
    "reflection_questions": [
        "How do you decide what information is most important when you have to summarise something quickly?",
        "A colleague gives you feedback on your work that you disagree with. How do you handle it?",
        "What does 'doing a good job' look like to you in this role?",
    ],
}


def _pick_sample_for_career(career_name: str) -> dict[str, Any]:
    """Select the best-matching sample tasks from the catalogue by keyword."""
    career_lower = career_name.lower()
    best_score = -1
    best_entry: dict[str, Any] | None = None
    for entry in _SAMPLE_CATALOGUE:
        score = sum(1 for kw in entry["keywords"] if kw in career_lower)
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_score == 0 or best_entry is None:
        return _GENERIC_SAMPLE

    # Mark every task and question as clearly labelled demo data
    import copy
    sample = copy.deepcopy(best_entry)
    sample.pop("keywords", None)
    return sample


def _build_simulation_prompt(career: str, profile: dict[str, Any]) -> str:
    """Build the Gemini prompt requesting 2 tasks and 3 questions for a career."""
    return (
        f"You are designing a career work simulation for PathSim.\n"
        f"The student's selected career is: {career}\n\n"
        f"Student profile:\n"
        f"- Education: {profile.get('education_degree', 'not specified')}\n"
        f"- Year: {profile.get('current_year', 'not specified')}\n"
        f"- Existing skills: {profile.get('existing_skills', 'not specified')}\n"
        f"- Interests: {profile.get('interests', 'not specified')}\n\n"
        "Generate exactly 2 realistic entry-level work tasks that this person "
        "would actually do on the job. Tasks must represent real work, not trivia, "
        "general career questions, or multiple-choice quizzes.\n\n"
        "Good examples:\n"
        "- Data Analyst: given a sample CSV with messy data, identify all quality issues\n"
        "- Backend Developer: read a buggy code snippet and explain the bug and the fix\n"
        "- UX Designer: critique a described checkout screen and suggest improvements\n"
        "- ML Engineer: diagnose why a classifier performs well on training data "
        "but poorly on test data\n\n"
        "For each task provide:\n"
        "- task_id: short unique identifier like T1, T2\n"
        "- title: short descriptive title\n"
        "- scenario: 2-3 sentence realistic workplace context\n"
        "- instructions: clear step-by-step instructions the student follows to complete the task\n"
        "- expected_output: description of what a good answer looks like\n"
        "- skills_tested: list of 3-5 specific skills this task assesses\n"
        "- evaluation_criteria: list of 4-5 specific, observable criteria a reviewer "
        "would use to judge the answer\n"
        "- difficulty: one of Beginner, Beginner-Intermediate, Intermediate\n\n"
        "Also generate exactly 3 short reflection questions about real on-the-job situations "
        "in this career. Questions should be open-ended, role-specific, and test "
        "professional judgment (not general knowledge).\n"
        "Return reflection_questions as a list of strings."
    )


def generate_simulation_tasks(
    career: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    """Generate 2 work tasks and 3 questions for the given career, with fallback.

    Returns the same envelope as generate_structured_json:
    {ok, source, label, data: {tasks, reflection_questions}, error}
    """
    sample = _pick_sample_for_career(career)
    prompt = _build_simulation_prompt(career, profile)

    result = generate_structured_json(
        prompt=prompt,
        expected_schema=SIMULATION_SCHEMA,
        sample_fallback=sample,
    )

    # Enforce limits: exactly 2 tasks, exactly 3 questions
    data = result.get("data") or {}
    tasks = (data.get("tasks") or [])[:2]
    questions = (data.get("reflection_questions") or [])[:3]

    if len(tasks) < 1:
        # Complete failure — return sample
        return {
            "ok": False,
            "source": "sample_fallback",
            "label": "Demo Data / Sample Fallback (Not AI-generated)",
            "data": sample,
            "error": result.get("error") or "AI returned no tasks. Showing demo tasks.",
        }

    return {
        "ok": result.get("ok", False),
        "source": result.get("source", "sample_fallback"),
        "label": result.get("label", "Demo Data / Sample Fallback (Not AI-generated)"),
        "data": {"tasks": tasks, "reflection_questions": questions},
        "error": result.get("error"),
    }

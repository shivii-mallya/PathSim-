"""Evidence-based skill assessment and skill-gap analysis for PathSim (Prompt 4).

Design principles:
- Gemini does NOT invent its own scoring criteria. Every criterion comes from
  the rubric already embedded in each simulation task (evaluation_criteria list).
- Scores are diagnostic estimates only, explicitly labelled as such.
- An unanswered or empty answer automatically receives a score of 0 with a
  clear explanation — no points are assumed.
- Skill-gap analysis uses configurable expected levels, not universal standards.
"""

from __future__ import annotations

from typing import Any

from ai_helper import generate_structured_json

# ---------------------------------------------------------------------------
# JSON schema for one task assessment
# ---------------------------------------------------------------------------

SKILL_SCORE_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "skill_scores": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "skill_name":     {"type": "STRING"},
                    "score":          {"type": "INTEGER"},   # 0-100
                    "evidence":       {"type": "STRING"},
                    "explanation":    {"type": "STRING"},
                    "what_was_missing": {"type": "STRING"},
                    "improvement":    {"type": "STRING"},
                },
                "required": [
                    "skill_name", "score", "evidence",
                    "explanation", "what_was_missing", "improvement",
                ],
            },
        },
        "demonstrated_strengths": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "priority_improvements": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "overall_feedback": {"type": "STRING"},
    },
    "required": [
        "skill_scores", "demonstrated_strengths",
        "priority_improvements", "overall_feedback",
    ],
}

# ---------------------------------------------------------------------------
# Configurable expected skill levels per role
#
# These are illustrative examples for educational use, NOT universal industry
# benchmarks. Each key is a career name fragment (matched case-insensitively).
# Values are {skill_name: expected_score (0–100)}.
# ---------------------------------------------------------------------------

ROLE_SKILL_REQUIREMENTS: dict[str, dict[str, int]] = {
    "data analyst": {
        "Data inspection":          65,
        "Critical thinking":        60,
        "Written communication":    55,
        "Data quality awareness":   65,
        "Data visualisation judgment": 55,
        "Business communication":   50,
        "SQL / querying":           60,
        "Analytical reasoning":     60,
    },
    "software developer": {
        "Code reading":             65,
        "Debugging":                70,
        "Written technical explanation": 55,
        "API design awareness":     55,
        "Database query understanding": 50,
        "Security awareness":       45,
        "Testing mindset":          50,
    },
    "backend developer": {
        "Code reading":             65,
        "Debugging":                70,
        "Written technical explanation": 55,
        "Database query understanding": 60,
        "API design awareness":     60,
        "Security awareness":       50,
        "Testing mindset":          55,
    },
    "ux designer": {
        "Heuristic evaluation":     60,
        "User empathy":             65,
        "Written communication":    60,
        "Research planning":        55,
        "Question design":          55,
        "User-centred thinking":    65,
        "Presentation of findings": 50,
    },
    "product designer": {
        "Heuristic evaluation":     60,
        "User empathy":             65,
        "Written communication":    60,
        "Research planning":        55,
        "Question design":          55,
        "User-centred thinking":    65,
        "Presentation of findings": 50,
    },
    "machine learning": {
        "Model evaluation":         65,
        "Overfitting diagnosis":    60,
        "Class imbalance awareness": 55,
        "Feature selection":        60,
        "Feature engineering":      55,
        "ML debugging":             60,
        "Written technical explanation": 50,
    },
    "cybersecurity": {
        "Log analysis":             60,
        "Threat identification":    65,
        "Incident response reasoning": 55,
        "Security controls knowledge": 60,
        "Cloud security basics":    55,
        "Risk identification":      60,
    },
    "product manager": {
        "Requirements gathering":   60,
        "Written communication":    65,
        "Product thinking":         60,
        "Prioritisation":           65,
        "Business impact thinking": 60,
        "Stakeholder translation":  55,
        "Decision-making":          55,
    },
}

# Default when no specific role match is found
_DEFAULT_REQUIREMENTS: dict[str, int] = {
    "Written communication":    55,
    "Critical thinking":        55,
    "Analytical reasoning":     50,
    "Professional judgment":    50,
}


def _get_role_requirements(career: str) -> dict[str, int]:
    """Return the expected skill levels for the given career (case-insensitive match)."""
    career_lower = career.lower()
    for key, reqs in ROLE_SKILL_REQUIREMENTS.items():
        if key in career_lower:
            return reqs
    return _DEFAULT_REQUIREMENTS


# ---------------------------------------------------------------------------
# Sample / demo fallback assessments (clearly labelled)
# ---------------------------------------------------------------------------

_STRONG_ANSWER_SAMPLE: dict[str, Any] = {
    "skill_scores": [
        {
            "skill_name": "Data inspection",
            "score": 78,
            "evidence": "[Demo] Answer identified 5 of 6 issues including inconsistent date formats, negative revenue, and missing customer ID.",
            "explanation": "[Demo] Strong identification of structural and value-level data quality problems with clear column references.",
            "what_was_missing": "[Demo] Did not mention the impossible date (month 13) in row 1003.",
            "improvement": "When reviewing dates, also check whether day/month values fall within valid calendar ranges, not just format consistency.",
        },
        {
            "skill_name": "Critical thinking",
            "score": 72,
            "evidence": "[Demo] Each issue was linked to a downstream impact (e.g. 'negative revenue will skew totals').",
            "explanation": "[Demo] Answer showed cause-and-effect reasoning rather than just listing symptoms.",
            "what_was_missing": "[Demo] Business severity ranking was missing — some issues are more urgent than others.",
            "improvement": "Prioritise issues by business impact (e.g. missing customer ID is more critical than capitalisation mismatch).",
        },
        {
            "skill_name": "Written communication",
            "score": 70,
            "evidence": "[Demo] Response was structured with numbered points and consistent formatting.",
            "explanation": "[Demo] Clear, readable output that a non-technical reader could follow.",
            "what_was_missing": "[Demo] A brief opening summary sentence would improve readability further.",
            "improvement": "Start your analysis with a 1-sentence overview before the detailed list.",
        },
    ],
    "demonstrated_strengths": [
        "[Demo] Systematic approach to data review",
        "[Demo] Connecting data problems to business impact",
        "[Demo] Clear and readable written output",
    ],
    "priority_improvements": [
        "[Demo] Learn to validate date ranges, not just formats",
        "[Demo] Prioritise issues by severity before listing them",
    ],
    "overall_feedback": (
        "[Demo — Sample Fallback, Not AI-generated] "
        "This is a solid entry-level data inspection effort. "
        "The student identified the majority of issues and linked them to real consequences. "
        "The main development area is completeness: edge cases like invalid calendar values "
        "and severity-ranked summaries will make the analysis more professional."
    ),
}

_WEAK_ANSWER_SAMPLE: dict[str, Any] = {
    "skill_scores": [
        {
            "skill_name": "Data inspection",
            "score": 18,
            "evidence": "[Demo] Answer mentioned that 'the data looks wrong' but did not identify any specific column or value.",
            "explanation": "[Demo] No concrete issue was named, so no demonstrated ability to systematically inspect a dataset.",
            "what_was_missing": "[Demo] Column names, specific row values, type of problem, impact, and fixes — all absent.",
            "improvement": "Work through each column one at a time and state: (1) column name, (2) what you observe, (3) why it matters.",
        },
        {
            "skill_name": "Critical thinking",
            "score": 10,
            "evidence": "[Demo] No cause-and-effect reasoning was present.",
            "explanation": "[Demo] The answer did not connect any observed pattern to a downstream consequence.",
            "what_was_missing": "[Demo] Any explanation of why a problem would affect analysis or reporting.",
            "improvement": "For every data problem you spot, ask: 'If I leave this as-is, what goes wrong in the report or model?'",
        },
        {
            "skill_name": "Written communication",
            "score": 22,
            "evidence": "[Demo] Response was two sentences with no structure or specific details.",
            "explanation": "[Demo] Too brief and unstructured for a professional data-quality review.",
            "what_was_missing": "[Demo] Structure, specifics, column references, and suggested fixes.",
            "improvement": "Use a numbered list with one entry per issue. Each entry should cover: column, problem, impact, fix.",
        },
    ],
    "demonstrated_strengths": [
        "[Demo] Recognised that something was wrong with the data (starting awareness)",
    ],
    "priority_improvements": [
        "[Demo] Learn to review datasets column by column with specific observations",
        "[Demo] Practice linking data problems to business outcomes",
        "[Demo] Structure written answers with clear headings or numbered lists",
    ],
    "overall_feedback": (
        "[Demo — Sample Fallback, Not AI-generated] "
        "The answer shows very early-stage data awareness but does not yet demonstrate "
        "the inspection skills needed for an entry-level analyst role. "
        "The priority is to practise structured data reviews: pick one column at a time, "
        "state exactly what you see, explain why it matters, and propose a fix."
    ),
}


def _build_assessment_prompt(
    task: dict[str, Any],
    answer: str,
    career: str,
) -> str:
    """Build the Gemini assessment prompt, anchoring criteria to the rubric."""
    skills = ", ".join(task.get("skills_tested") or [])
    criteria = "\n".join(
        f"  - {c}" for c in (task.get("evaluation_criteria") or [])
    )
    return (
        f"You are assessing a student's answer to a career simulation task on PathSim.\n\n"
        f"Career: {career}\n"
        f"Task: {task.get('title', '')}\n"
        f"Task scenario: {task.get('scenario', '')}\n"
        f"Task instructions: {task.get('instructions', '')}\n"
        f"Expected output description: {task.get('expected_output', '')}\n\n"
        f"Skills this task tests: {skills}\n\n"
        f"Evaluation rubric (you MUST score only against these criteria — do not invent others):\n"
        f"{criteria}\n\n"
        f"Student's answer:\n\"\"\"\n{answer}\n\"\"\"\n\n"
        "IMPORTANT RULES:\n"
        "1. Score each skill from 0 to 100 as a DIAGNOSTIC ESTIMATE ONLY.\n"
        "2. If the answer is empty or does not mention a skill, the score MUST be 0 and "
        "   evidence MUST state 'No evidence provided'.\n"
        "3. Only award points when the student's text contains explicit, observable evidence.\n"
        "4. Never assume a skill was demonstrated if the answer does not prove it.\n"
        "5. Keep all explanations plain-English and beginner-friendly.\n\n"
        "Return one skill_score object per skill tested. Also return:\n"
        "- demonstrated_strengths: list of 1-3 specific things the student did well\n"
        "  (empty list if the answer showed no strengths)\n"
        "- priority_improvements: list of 2-3 specific, actionable next steps\n"
        "- overall_feedback: 2-4 sentence plain-English summary treating the score "
        "  as a diagnostic estimate, not a validated measurement"
    )


def assess_task_answer(
    task: dict[str, Any],
    answer: str,
    career: str,
    is_strong_demo: bool = True,
) -> dict[str, Any]:
    """Score one task answer against its rubric using Gemini, with clearly labelled fallback.

    Args:
        task: The simulation task dict (must contain skills_tested and evaluation_criteria).
        answer: The student's submitted answer text.
        career: The selected career name (for context).
        is_strong_demo: Selects which sample fallback to use when API is unavailable.

    Returns:
        {ok, source, label, data: {skill_scores, demonstrated_strengths,
         priority_improvements, overall_feedback}, error}
    """
    # Empty answer → score 0 on all skills immediately, no API call
    if not answer or not answer.strip():
        skills = task.get("skills_tested") or ["General skill"]
        zero_scores = [
            {
                "skill_name": skill,
                "score": 0,
                "evidence": "No evidence provided — answer was empty.",
                "explanation": "No answer was submitted so no skill can be demonstrated.",
                "what_was_missing": "A written response addressing the task instructions.",
                "improvement": "Submit a written answer, even a rough draft, to receive diagnostic feedback.",
            }
            for skill in skills
        ]
        return {
            "ok": False,
            "source": "empty_answer",
            "label": "No Answer Submitted",
            "data": {
                "skill_scores": zero_scores,
                "demonstrated_strengths": [],
                "priority_improvements": ["Submit an answer to receive diagnostic feedback."],
                "overall_feedback": "No answer was provided for this task.",
            },
            "error": "Answer was empty.",
        }

    sample = _STRONG_ANSWER_SAMPLE if is_strong_demo else _WEAK_ANSWER_SAMPLE
    prompt = _build_assessment_prompt(task, answer, career)

    result = generate_structured_json(
        prompt=prompt,
        expected_schema=SKILL_SCORE_SCHEMA,
        sample_fallback=sample,
    )

    # Clamp all scores to [0, 100] and ensure integers
    data = result.get("data") or {}
    for entry in data.get("skill_scores") or []:
        raw = entry.get("score", 0)
        try:
            entry["score"] = max(0, min(100, int(raw)))
        except (TypeError, ValueError):
            entry["score"] = 0

    return result


def assess_all_tasks(
    tasks: list[dict[str, Any]],
    answers: dict[str, str],
    career: str,
) -> list[dict[str, Any]]:
    """Run assess_task_answer for every task; return a list of result dicts."""
    results = []
    for task in tasks:
        task_id = task.get("task_id", "")
        answer = answers.get(task_id, "")
        # Use strong demo heuristic: answer > 80 chars is "strong" for fallback selection
        is_strong = len(answer.strip()) > 80
        result = assess_task_answer(task, answer, career, is_strong_demo=is_strong)
        result["task_id"] = task_id
        result["task_title"] = task.get("title", task_id)
        results.append(result)
    return results


# ---------------------------------------------------------------------------
# Skill-gap analysis
# ---------------------------------------------------------------------------


def compute_skill_gap(
    assessment_results: list[dict[str, Any]],
    career: str,
) -> dict[str, Any]:
    """Compare demonstrated scores with configurable role requirements.

    Args:
        assessment_results: Output of assess_all_tasks().
        career: The student's selected career name.

    Returns:
        {
          role_requirements: {skill: expected_score},
          demonstrated: {skill: score},
          gaps: [{skill, demonstrated, required, gap}],  # positive gap = shortfall
          top_gaps: [same, top 3 by gap],
          strongest_skills: [same, top 3 by score],
        }
    """
    requirements = _get_role_requirements(career)

    # Aggregate demonstrated scores: average across tasks when skill appears multiple times
    skill_totals: dict[str, list[int]] = {}
    for result in assessment_results:
        for entry in (result.get("data") or {}).get("skill_scores") or []:
            skill = entry.get("skill_name", "").strip()
            score = int(entry.get("score", 0))
            if skill:
                skill_totals.setdefault(skill, []).append(score)

    demonstrated: dict[str, int] = {
        skill: round(sum(scores) / len(scores))
        for skill, scores in skill_totals.items()
        if scores
    }

    # Build gap table: compare demonstrated vs. required for every required skill
    gaps: list[dict[str, Any]] = []
    for skill, required in requirements.items():
        demo_score = demonstrated.get(skill, 0)
        gap = required - demo_score  # positive = shortfall, negative = exceeds requirement
        gaps.append({
            "skill": skill,
            "demonstrated": demo_score,
            "required": required,
            "gap": gap,
        })

    # Also add any demonstrated skills NOT in requirements (bonus)
    required_skill_names = set(requirements.keys())
    for skill, score in demonstrated.items():
        if skill not in required_skill_names:
            gaps.append({
                "skill": skill,
                "demonstrated": score,
                "required": 0,
                "gap": -score,  # always ahead of a 0 requirement
            })

    # Sort by gap descending (biggest shortfall first)
    gaps.sort(key=lambda g: g["gap"], reverse=True)
    top_gaps = [g for g in gaps if g["gap"] > 0][:3]

    # Strongest: highest demonstrated scores (only where we have evidence)
    strongest_skills = sorted(
        [g for g in gaps if g["demonstrated"] > 0],
        key=lambda g: g["demonstrated"],
        reverse=True,
    )[:3]

    return {
        "role_requirements": requirements,
        "demonstrated": demonstrated,
        "gaps": gaps,
        "top_gaps": top_gaps,
        "strongest_skills": strongest_skills,
    }

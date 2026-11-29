"""Career suggestion logic and schema for PathSim onboarding (Prompt 2)."""

from __future__ import annotations

import re
from typing import Any

from ai_helper import generate_structured_json

CAREER_SUGGESTIONS_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "careers": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "career_name": {"type": "STRING"},
                    "why_it_suits": {"type": "STRING"},
                    "typical_entry_level_work": {"type": "STRING"},
                    "example_task": {"type": "STRING"},
                },
                "required": [
                    "career_name",
                    "why_it_suits",
                    "typical_entry_level_work",
                    "example_task",
                ],
            },
        }
    },
    "required": ["careers"],
}


_DEMO_TRACKS: list[dict[str, Any]] = [
    {
        "keywords": {"python", "data", "sql", "excel", "analytics", "statistics", "math", "ml", "ai", "research"},
        "career_name": "Junior Data Analyst (Demo Data)",
        "why_it_suits": "Fits students interested in turning numbers, spreadsheets, or Python scripts into clear insights.",
        "typical_entry_level_work": "Cleaning datasets, writing SQL queries, building charts, and summarizing weekly trends for a team.",
        "example_task": "Analyze a 500-row student survey CSV to find the top 3 factors linked to course completion.",
    },
    {
        "keywords": {"code", "programming", "python", "java", "javascript", "web", "app", "software", "computer", "cs", "backend", "frontend"},
        "career_name": "Associate Software Developer (Demo Data)",
        "why_it_suits": "Matches technical curiosity and problem-solving skills with building working software features.",
        "typical_entry_level_work": "Fixing bugs, writing small API endpoints or UI components, writing unit tests, and reviewing pull requests.",
        "example_task": "Build and test a small REST endpoint or form validation helper for a student portal feature.",
    },
    {
        "keywords": {"design", "ui", "ux", "figma", "art", "creative", "visual", "product", "user", "psychology", "writing", "media"},
        "career_name": "Junior UX / Product Designer (Demo Data)",
        "why_it_suits": "Blends empathy for users, visual communication, and structured problem-solving.",
        "typical_entry_level_work": "Conducting user interviews, sketching wireframes, organizing usability tests, and refining interface flows.",
        "example_task": "Redesign a confusing 4-step course signup screen into a clear 2-step wireframe with user feedback notes.",
    },
    {
        "keywords": {"security", "network", "linux", "cyber", "cloud", "it", "systems", "infrastructure"},
        "career_name": "Junior Cybersecurity / Cloud Support Analyst (Demo Data)",
        "why_it_suits": "Ideal for learners who enjoy troubleshooting systems, spotting risks, and protecting infrastructure.",
        "typical_entry_level_work": "Monitoring security alerts, reviewing access permissions, documenting incidents, and auditing basic configs.",
        "example_task": "Review a sample login activity log to flag suspicious failed-attempt patterns and propose 3 fixes.",
    },
    {
        "keywords": {"business", "marketing", "finance", "management", "commerce", "economics", "communication", "strategy", "sales"},
        "career_name": "Associate Product / Business Operations Analyst (Demo Data)",
        "why_it_suits": "Great for students who connect user needs, team coordination, and practical business metrics.",
        "typical_entry_level_work": "Tracking KPIs, preparing competitor comparisons, prioritizing customer feedback, and writing feature briefs.",
        "example_task": "Compare three competing student study apps and write a 1-page recommendation on one feature to improve.",
    },
    {
        "keywords": {"biology", "health", "bio", "medicine", "chemistry", "lab", "science", "nursing"},
        "career_name": "Health Informatics / Clinical Data Coordinator (Demo Data)",
        "why_it_suits": "Connects science or healthcare knowledge with structured records, quality checks, and digital tools.",
        "typical_entry_level_work": "Organizing study records, checking data accuracy, supporting digital health workflows, and preparing summaries.",
        "example_task": "Audit a sample clinic intake checklist to identify missing fields and suggest a cleaner digital workflow.",
    },
]


def build_career_suggestions_prompt(profile: dict[str, Any]) -> str:
    """Create a clear, structured prompt for Gemini career path suggestions."""
    return (
        "You are a practical career advisor for students on PathSim.\n"
        "Based on the student profile below, suggest 3 distinct, realistic entry-level career paths "
        "(minimum 2, maximum 3).\n"
        "Tailor every suggestion directly to the student's degree, year, interests, existing skills, "
        "weekly available hours, and target timeline.\n\n"
        f"Student Profile:\n"
        f"- Education & Degree: {profile.get('education_degree', '')}\n"
        f"- Current Year: {profile.get('current_year', '')}\n"
        f"- Interests: {profile.get('interests', '')}\n"
        f"- Existing Skills: {profile.get('existing_skills', '')}\n"
        f"- Weekly Available Hours: {profile.get('weekly_hours', 0)} hours/week\n"
        f"- Target Timeline: {profile.get('target_timeline', '')}\n\n"
        "For each career, provide:\n"
        "- career_name: Clear, realistic job/career title\n"
        "- why_it_suits: Specific explanation connecting this career to their profile\n"
        "- typical_entry_level_work: What a junior/entry-level person actually does day to day\n"
        "- example_task: One concrete, beginner-accessible task they could try in a simulation"
    )


def build_sample_career_suggestions(profile: dict[str, Any]) -> dict[str, Any]:
    """Return clearly labelled demo career suggestions tailored lightly to profile keywords."""
    combined_text = " ".join(
        [
            str(profile.get("education_degree", "")),
            str(profile.get("interests", "")),
            str(profile.get("existing_skills", "")),
        ]
    ).lower()

    tokens = {
        word.strip(".,;:!?()[]{}\"'/-")
        for word in combined_text.split()
        if word.strip(".,;:!?()[]{}\"'/-")
    }

    scored_tracks: list[tuple[int, dict[str, Any]]] = []
    for track in _DEMO_TRACKS:
        score = sum(
            1
            for kw in track["keywords"]
            if kw in tokens or re.search(rf"\b{re.escape(kw)}\b", combined_text)
        )
        scored_tracks.append((score, track))

    scored_tracks.sort(key=lambda pair: pair[0], reverse=True)
    selected_tracks = [track for _, track in scored_tracks[:3]]

    profile_summary = (
        f"{profile.get('education_degree', 'your background')} "
        f"({profile.get('weekly_hours', 0)} hrs/week, {profile.get('target_timeline', 'flexible')} timeline)"
    )

    careers = []
    for track in selected_tracks:
        careers.append(
            {
                "career_name": track["career_name"],
                "why_it_suits": f"[Demo Data] Tailored for {profile_summary}: {track['why_it_suits']}",
                "typical_entry_level_work": track["typical_entry_level_work"],
                "example_task": track["example_task"],
            }
        )

    return {"careers": careers}


def suggest_careers_for_profile(profile: dict[str, Any]) -> dict[str, Any]:
    """Generate 2-3 career suggestions for an unsure student using Gemini with demo fallback."""
    prompt = build_career_suggestions_prompt(profile)
    sample_fallback = build_sample_career_suggestions(profile)

    result = generate_structured_json(
        prompt=prompt,
        expected_schema=CAREER_SUGGESTIONS_SCHEMA,
        sample_fallback=sample_fallback,
    )

    careers = result.get("data", {}).get("careers", [])
    if len(careers) < 2:
        return {
            "ok": False,
            "source": "sample_fallback",
            "label": "Demo Data / Sample Fallback (Not AI-generated)",
            "data": sample_fallback,
            "error": (
                result.get("error")
                or "AI returned fewer than 2 career suggestions. Showing clearly labelled demo data."
            ),
        }

    # Keep 2-3 suggestions as requested.
    trimmed_data = {"careers": careers[:3]}
    label = (
        "AI-generated (Gemini)"
        if result.get("ok")
        else "Demo Data / Sample Fallback (Not AI-generated)"
    )

    return {
        "ok": bool(result.get("ok")),
        "source": result.get("source", "sample_fallback"),
        "label": label,
        "data": trimmed_data,
        "error": result.get("error"),
    }

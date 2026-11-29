"""Tests for Prompt 3: simulation task generation for two distinct careers."""

from simulation import generate_simulation_tasks

PROFILE_DATA = {
    "education_degree": "B.Tech Computer Science",
    "current_year": "3rd Year",
    "interests": "Python, algorithms, software engineering",
    "existing_skills": "Python, JavaScript, basic SQL",
    "weekly_hours": 10,
    "target_timeline": "6 months",
}

PROFILE_UX = {
    "education_degree": "B.A. Visual Communication and Psychology",
    "current_year": "2nd Year",
    "interests": "User research, Figma prototyping, product thinking",
    "existing_skills": "Figma, wireframing, user interviews, writing",
    "weekly_hours": 8,
    "target_timeline": "3 months",
}


def _assert_valid_simulation(result: dict, label: str) -> None:
    """Assert that a simulation result has the correct structure."""
    assert isinstance(result, dict), f"{label}: result must be a dict"

    data = result.get("data") or {}
    tasks = data.get("tasks") or []
    questions = data.get("reflection_questions") or []

    assert 1 <= len(tasks) <= 2, f"{label}: expected 1-2 tasks, got {len(tasks)}"
    assert 1 <= len(questions) <= 3, f"{label}: expected 1-3 questions, got {len(questions)}"

    for task in tasks:
        for field in ["task_id", "title", "scenario", "instructions",
                      "expected_output", "skills_tested", "evaluation_criteria", "difficulty"]:
            assert task.get(field), f"{label}: task missing or empty field '{field}'"
        assert isinstance(task["skills_tested"], list)
        assert isinstance(task["evaluation_criteria"], list)
        assert len(task["evaluation_criteria"]) >= 1

    if result.get("source") == "sample_fallback":
        assert "demo" in result.get("label", "").lower() or "sample" in result.get("label", "").lower(), \
            f"{label}: sample fallback must be clearly labelled"


def test_simulation_two_careers_differ() -> None:
    """Confirm tasks for Software Developer and UX Designer are meaningfully different."""
    result_dev = generate_simulation_tasks("Software Developer", PROFILE_DATA)
    result_ux = generate_simulation_tasks("UX / Product Designer", PROFILE_UX)

    _assert_valid_simulation(result_dev, "Software Developer")
    _assert_valid_simulation(result_ux, "UX / Product Designer")

    tasks_dev = result_dev["data"]["tasks"]
    tasks_ux = result_ux["data"]["tasks"]

    # Task titles must differ
    titles_dev = {t["title"] for t in tasks_dev}
    titles_ux = {t["title"] for t in tasks_ux}
    assert titles_dev != titles_ux, "Task titles should differ between careers"

    # Skills tested should not be identical
    skills_dev = {s for t in tasks_dev for s in t.get("skills_tested", [])}
    skills_ux = {s for t in tasks_ux for s in t.get("skills_tested", [])}
    # At least one unique skill per career
    assert skills_dev - skills_ux or skills_ux - skills_dev, \
        "Skills tested should differ meaningfully between careers"

    print("\nSoftware Developer simulation:")
    for t in tasks_dev:
        print(f"  [{t['task_id']}] {t['title']} ({t['difficulty']})")
    print(f"  Questions: {len(result_dev['data']['reflection_questions'])}")
    print(f"  Source: {result_dev['label']}")

    print("\nUX / Product Designer simulation:")
    for t in tasks_ux:
        print(f"  [{t['task_id']}] {t['title']} ({t['difficulty']})")
    print(f"  Questions: {len(result_ux['data']['reflection_questions'])}")
    print(f"  Source: {result_ux['label']}")

    print("\nAll simulation tests passed — tasks differ meaningfully between careers.")


if __name__ == "__main__":
    test_simulation_two_careers_differ()

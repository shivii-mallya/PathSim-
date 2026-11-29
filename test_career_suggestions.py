"""Tests for Prompt 2: onboarding flows and distinct career suggestions."""

from streamlit.testing.v1 import AppTest

from career_suggestions import suggest_careers_for_profile

PROFILE_A = {
    "education_degree": "B.Tech Computer Science",
    "current_year": "2nd Year",
    "interests": "Machine learning, Python scripting, analyzing datasets",
    "existing_skills": "Python, SQL, basic statistics",
    "career_goal_input": "I'm not sure",
    "weekly_hours": 12,
    "target_timeline": "6 months",
}

PROFILE_B = {
    "education_degree": "B.A. Psychology and Visual Media",
    "current_year": "3rd Year",
    "interests": "User psychology, visual storytelling, Figma prototyping, product communication",
    "existing_skills": "Figma, user interviews, writing, presentation design",
    "career_goal_input": "I'm not sure",
    "weekly_hours": 8,
    "target_timeline": "3 months",
}


def test_two_profiles_differ_meaningfully() -> None:
    """Confirm two distinct student profiles receive meaningfully different suggestions."""
    result_a = suggest_careers_for_profile(PROFILE_A)
    result_b = suggest_careers_for_profile(PROFILE_B)

    for label, result in [("Profile A", result_a), ("Profile B", result_b)]:
        careers = result["data"]["careers"]
        assert 2 <= len(careers) <= 3, f"{label} should return 2-3 careers"
        for career in careers:
            assert career["career_name"].strip()
            assert career["why_it_suits"].strip()
            assert career["typical_entry_level_work"].strip()
            assert career["example_task"].strip()

        if result["source"] == "sample_fallback":
            assert "demo" in result["label"].lower()

    names_a = [c["career_name"] for c in result_a["data"]["careers"]]
    names_b = [c["career_name"] for c in result_b["data"]["careers"]]

    assert names_a[0] != names_b[0], "Top career suggestion should differ between profiles."
    assert set(names_a) != set(names_b), "Suggested career sets should differ meaningfully."

    print(f"\nProfile A source: {result_a['label']}")
    for c in result_a["data"]["careers"]:
        print(f"  - {c['career_name']}: {c['example_task']}")

    print(f"\nProfile B source: {result_b['label']}")
    for c in result_b["data"]["careers"]:
        print(f"  - {c['career_name']}: {c['example_task']}")

    print("\nConfirmed: Suggestions for Profile A and Profile B differ meaningfully!")


def test_streamlit_onboarding_flows() -> None:
    """Verify both direct career selection and 'I'm not sure' suggestion flows in app.py."""
    # Flow 1: Direct career goal selection
    at = AppTest.from_file("app.py").run()
    assert not at.exception
    at.text_input[0].set_value("B.Sc. Data Science")
    at.text_area[0].set_value("Data analytics and statistics")
    at.text_area[1].set_value("Python, Excel")
    at.selectbox[1].set_value("Data Analyst")
    at.button[0].click().run()
    assert not at.exception
    assert at.session_state["onboarding_completed"] is True
    assert at.session_state["selected_career"] == "Data Analyst"
    assert at.session_state["student_profile"]["education_degree"] == "B.Sc. Data Science"

    # Flow 2: "I'm not sure" -> career suggestions -> select second suggestion -> Continue
    at = AppTest.from_file("app.py").run()
    at.radio[0].set_value("I'm not sure").run()
    assert not at.exception
    at.text_input[0].set_value("B.A. Psychology and Visual Media")
    at.text_area[0].set_value("User psychology, Figma prototyping, product strategy")
    at.text_area[1].set_value("Figma, user interviews, writing")
    at.button[0].click().run()
    assert not at.exception

    suggestions = at.session_state["career_suggestions_result"]["data"]["careers"]
    assert 2 <= len(suggestions) <= 3

    chosen_option = suggestions[1]["career_name"]
    at.radio[0].set_value(chosen_option)
    continue_btn = next(b for b in at.button if b.label == "Continue")
    continue_btn.click().run()
    assert not at.exception
    assert at.session_state["onboarding_completed"] is True
    assert at.session_state["selected_career"] == chosen_option
    assert at.session_state["student_profile"]["selected_career"] == chosen_option
    print(f"Streamlit UI flows passed! Selected via suggestions: {chosen_option}")


if __name__ == "__main__":
    test_two_profiles_differ_meaningfully()
    test_streamlit_onboarding_flows()

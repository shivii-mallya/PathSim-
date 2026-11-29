"""Streamlit entry point for PathSim (Onboarding & Career Suggestions)."""

import streamlit as st

from ai_helper import is_api_key_configured
from career_suggestions import suggest_careers_for_profile

COMMON_CAREER_GOALS = [
    "Data Analyst",
    "Software Developer",
    "UX / Product Designer",
    "Product Manager",
    "Cybersecurity Analyst",
    "Machine Learning Engineer",
    "Other (type my own)",
]

YEAR_OPTIONS = [
    "1st Year",
    "2nd Year",
    "3rd Year",
    "4th Year / Final Year",
    "High School",
    "Graduate / Recent Grad",
    "Other",
]

TIMELINE_OPTIONS = [
    "1 month",
    "3 months",
    "6 months",
    "12 months",
    "Flexible",
]


def _init_session_state() -> None:
    """Initialize required Streamlit session_state keys."""
    defaults = {
        "student_profile": None,
        "selected_career": None,
        "career_suggestions_result": None,
        "onboarding_completed": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _reset_onboarding() -> None:
    """Clear stored onboarding profile and career selection."""
    st.session_state["student_profile"] = None
    st.session_state["selected_career"] = None
    st.session_state["career_suggestions_result"] = None
    st.session_state["onboarding_completed"] = False


def _render_sidebar_status() -> None:
    """Show AI configuration status and quick reset controls in the sidebar."""
    with st.sidebar:
        st.header("PathSim Status")
        if is_api_key_configured():
            st.success("Gemini API key configured")
        else:
            st.warning("Demo fallback mode (no GEMINI_API_KEY in .env)")

        st.caption(
            "Flow: Profile → Career suggestions → Career tasks → Student answers → "
            "Assessment → Skill gaps → Roadmap → Progress → Reassessment → Re-plan"
        )

        if st.session_state.get("selected_career"):
            st.info(f"Selected career: {st.session_state['selected_career']}")

        if st.session_state.get("student_profile") is not None:
            if st.button("Start Over / Reset Profile"):
                _reset_onboarding()
                st.rerun()


def _render_onboarding_form() -> None:
    """Render the student profile onboarding form."""
    st.markdown("### Step 1: Student Onboarding Profile")
    st.write(
        "Tell us about your background, skills, and time commitment. "
        "If you already know your target career, select it directly; otherwise, "
        "choose **I'm not sure** and PathSim will suggest 2–3 fitting paths."
    )

    existing_profile = st.session_state.get("student_profile") or {}
    default_goal_mode = (
        "I'm not sure"
        if existing_profile.get("career_goal_input") == "I'm not sure"
        else "I already know my career goal"
    )

    goal_mode = st.radio(
        "Do you have a target career goal?",
        options=["I already know my career goal", "I'm not sure"],
        index=0 if default_goal_mode == "I already know my career goal" else 1,
        horizontal=True,
    )

    with st.form("onboarding_form"):
        education_degree = st.text_input(
            "Education and degree",
            value=existing_profile.get("education_degree", ""),
            placeholder="e.g., B.Tech Computer Science, B.A. Psychology, High School",
        )

        saved_year = existing_profile.get("current_year", YEAR_OPTIONS[0])
        year_index = YEAR_OPTIONS.index(saved_year) if saved_year in YEAR_OPTIONS else 0
        current_year = st.selectbox("Current year", options=YEAR_OPTIONS, index=year_index)

        interests = st.text_area(
            "Interests",
            value=existing_profile.get("interests", ""),
            placeholder="e.g., Data visualization, healthcare apps, user research, coding puzzles",
            height=80,
        )

        existing_skills = st.text_area(
            "Existing skills",
            value=existing_profile.get("existing_skills", ""),
            placeholder="e.g., Python basics, Excel, Figma, writing, SQL",
            height=80,
        )

        selected_preset_goal = COMMON_CAREER_GOALS[0]
        custom_goal = ""
        if goal_mode == "I already know my career goal":
            saved_goal = existing_profile.get("career_goal_input", "")
            if saved_goal in COMMON_CAREER_GOALS[:-1]:
                goal_index = COMMON_CAREER_GOALS.index(saved_goal)
            elif saved_goal and saved_goal != "I'm not sure":
                goal_index = len(COMMON_CAREER_GOALS) - 1
                custom_goal = saved_goal
            else:
                goal_index = 0

            selected_preset_goal = st.selectbox(
                "Select your career goal",
                options=COMMON_CAREER_GOALS,
                index=goal_index,
            )
            custom_goal = st.text_input(
                "Custom career goal (required if you chose 'Other')",
                value=custom_goal,
                placeholder="e.g., Bioinformatics Specialist",
            )
        else:
            st.info("Career goal set to **I'm not sure**. Click Continue to get 2–3 tailored career suggestions.")

        weekly_hours = st.slider(
            "Weekly available hours",
            min_value=1,
            max_value=40,
            value=int(existing_profile.get("weekly_hours", 8)),
        )

        saved_timeline = existing_profile.get("target_timeline", TIMELINE_OPTIONS[1])
        timeline_index = (
            TIMELINE_OPTIONS.index(saved_timeline)
            if saved_timeline in TIMELINE_OPTIONS
            else 1
        )
        target_timeline = st.selectbox(
            "Target timeline",
            options=TIMELINE_OPTIONS,
            index=timeline_index,
        )

        submitted = st.form_submit_button("Continue", type="primary")

    if not submitted:
        return

    if not education_degree.strip() or not interests.strip() or not existing_skills.strip():
        st.error("Please fill in your education/degree, interests, and existing skills before continuing.")
        return

    if goal_mode == "I already know my career goal":
        chosen_goal = (
            custom_goal.strip()
            if selected_preset_goal == "Other (type my own)"
            else selected_preset_goal
        )
        if not chosen_goal:
            st.error("Please enter your custom career goal or switch to 'I'm not sure'.")
            return

        profile = {
            "education_degree": education_degree.strip(),
            "current_year": current_year,
            "interests": interests.strip(),
            "existing_skills": existing_skills.strip(),
            "career_goal_input": chosen_goal,
            "weekly_hours": int(weekly_hours),
            "target_timeline": target_timeline,
            "selected_career": chosen_goal,
            "selected_career_details": {
                "career_name": chosen_goal,
                "selection_type": "direct",
            },
        }
        st.session_state["student_profile"] = profile
        st.session_state["selected_career"] = chosen_goal
        st.session_state["career_suggestions_result"] = None
        st.session_state["onboarding_completed"] = True
        st.rerun()
    else:
        profile = {
            "education_degree": education_degree.strip(),
            "current_year": current_year,
            "interests": interests.strip(),
            "existing_skills": existing_skills.strip(),
            "career_goal_input": "I'm not sure",
            "weekly_hours": int(weekly_hours),
            "target_timeline": target_timeline,
            "selected_career": None,
            "selected_career_details": None,
        }
        st.session_state["student_profile"] = profile
        st.session_state["selected_career"] = None
        st.session_state["onboarding_completed"] = False

        with st.spinner("Generating 2–3 tailored career suggestions..."):
            st.session_state["career_suggestions_result"] = suggest_careers_for_profile(profile)
        st.rerun()


def _render_career_suggestions() -> None:
    """Display 2-3 career suggestions for unsure students and let them select one."""
    result = st.session_state["career_suggestions_result"]
    careers = result.get("data", {}).get("careers", [])

    st.markdown("### Step 2: Suggested Career Paths")
    if result.get("ok"):
        st.success(f"Source: {result.get('label', 'AI-generated (Gemini)')}")
    else:
        st.warning(
            "Demo Data Notice: Showing sample fallback suggestions (not live AI output)."
        )
        if result.get("error"):
            st.caption(result["error"])

    for index, career in enumerate(careers, start=1):
        with st.container(border=True):
            st.markdown(f"#### {index}. {career['career_name']}")
            st.markdown(f"**Why it may suit your profile:** {career['why_it_suits']}")
            st.markdown(f"**Typical entry-level work:** {career['typical_entry_level_work']}")
            st.markdown(f"**Example task:** {career['example_task']}")

    career_names = [career["career_name"] for career in careers]
    chosen_name = st.radio("Select one career path to continue:", options=career_names)

    col1, col2 = st.columns([1, 3])
    with col1:
        continue_clicked = st.button("Continue", type="primary")
    with col2:
        edit_clicked = st.button("Back to Edit Profile")

    if edit_clicked:
        st.session_state["career_suggestions_result"] = None
        st.rerun()

    if continue_clicked:
        chosen_details = next(
            (career for career in careers if career["career_name"] == chosen_name),
            {"career_name": chosen_name},
        )
        profile = dict(st.session_state["student_profile"] or {})
        profile["selected_career"] = chosen_name
        profile["selected_career_details"] = chosen_details

        st.session_state["student_profile"] = profile
        st.session_state["selected_career"] = chosen_name
        st.session_state["onboarding_completed"] = True
        st.rerun()


def _render_profile_confirmation() -> None:
    """Confirm the saved profile and selected career stored in st.session_state."""
    profile = st.session_state.get("student_profile") or {}
    selected_career = st.session_state.get("selected_career")

    st.success(f"Onboarding complete! Selected career path: **{selected_career}**")
    st.markdown("### Saved Student Profile & Career Selection")

    with st.container(border=True):
        st.markdown(f"**Selected Career:** {selected_career}")
        st.markdown(f"**Education & Degree:** {profile.get('education_degree', '')}")
        st.markdown(f"**Current Year:** {profile.get('current_year', '')}")
        st.markdown(f"**Interests:** {profile.get('interests', '')}")
        st.markdown(f"**Existing Skills:** {profile.get('existing_skills', '')}")
        st.markdown(f"**Weekly Available Hours:** {profile.get('weekly_hours', 0)} hrs/week")
        st.markdown(f"**Target Timeline:** {profile.get('target_timeline', '')}")

    details = profile.get("selected_career_details") or {}
    if details.get("example_task"):
        with st.container(border=True):
            st.markdown("#### Selected Career Snapshot")
            st.markdown(f"**Why it suits you:** {details.get('why_it_suits', '')}")
            st.markdown(f"**Typical entry-level work:** {details.get('typical_entry_level_work', '')}")
            st.markdown(f"**Example task:** {details.get('example_task', '')}")

    st.info(
        "Your profile and selected career are saved in `st.session_state`. "
        "Career simulation tasks, diagnostic assessments, and adaptive roadmaps "
        "will be added in upcoming phases."
    )

    if st.button("Edit Profile or Change Career"):
        st.session_state["onboarding_completed"] = False
        st.rerun()


def main() -> None:
    """Run the PathSim Streamlit application."""
    st.set_page_config(
        page_title="PathSim — Career Simulation & Learning Roadmap",
        page_icon="🧭",
        layout="centered",
    )
    _init_session_state()
    _render_sidebar_status()

    st.title("PathSim")
    st.subheader("AI-Powered Career Simulation & Adaptive Learning Roadmap")
    st.divider()

    if st.session_state["onboarding_completed"] and st.session_state["selected_career"]:
        _render_profile_confirmation()
    elif st.session_state["career_suggestions_result"] is not None:
        _render_career_suggestions()
    else:
        _render_onboarding_form()


if __name__ == "__main__":
    main()

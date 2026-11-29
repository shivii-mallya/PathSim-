"""PathSim — main Streamlit entry point.

Navigation sections (architecture rule):
  Home / Dashboard  → overview and status
  My Profile        → onboarding form + career suggestions (Phase 2)
  Career Simulation → work tasks + reflection questions (Phase 3)
  Skill Assessment  → evidence-based scoring + skill-gap chart (Phase 4)
  My Roadmap        → (future)
  My Progress       → (future)

session_state keys used across sections:
  student_profile          dict | None
  selected_career          str  | None
  career_suggestions_result dict | None
  onboarding_completed     bool
  simulation_result        dict | None
  simulation_answers       dict
  sim_active_task_index    int
  simulation_submitted     bool
  assessment_results       list | None   ← new in Phase 4
  skill_gap                dict | None   ← new in Phase 4
"""

import streamlit as st
import plotly.graph_objects as go

from ai_helper import is_api_key_configured
from career_suggestions import suggest_careers_for_profile
from simulation import generate_simulation_tasks
from assessment import assess_all_tasks, compute_skill_gap

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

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

NAV_SECTIONS = [
    "🏠  Home / Dashboard",
    "👤  My Profile",
    "💼  Career Simulation",
    "📊  Skill Assessment",
    "🗺️  My Roadmap",
    "📈  My Progress",
]

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------


def _init_session_state() -> None:
    defaults = {
        "student_profile": None,
        "selected_career": None,
        "career_suggestions_result": None,
        "onboarding_completed": False,
        "simulation_result": None,
        "simulation_answers": {},       # task_id → answer text
        "sim_active_task_index": 0,
        "simulation_submitted": False,
        "assessment_results": None,     # list of per-task assessment dicts (Phase 4)
        "skill_gap": None,              # skill-gap analysis dict (Phase 4)
        "nav_section": NAV_SECTIONS[0],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _go_to(section: str) -> None:
    """Navigate to a named sidebar section and trigger a rerun."""
    st.session_state["nav_section"] = section
    st.rerun()


# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------


def _render_sidebar() -> str:
    """Render the sidebar nav and return the currently selected section name."""
    with st.sidebar:
        st.image(
            "https://em-content.zobj.net/source/twitter/376/compass_1f9ed.png",
            width=48,
        )
        st.title("PathSim")
        st.caption("AI-Powered Career Platform")
        st.divider()

        current = st.session_state.get("nav_section", NAV_SECTIONS[0])
        idx = NAV_SECTIONS.index(current) if current in NAV_SECTIONS else 0
        selected = st.radio(
            "Navigate",
            options=NAV_SECTIONS,
            index=idx,
            label_visibility="collapsed",
        )
        st.session_state["nav_section"] = selected

        st.divider()

        # Status chips
        if is_api_key_configured():
            st.success("Gemini API ready", icon="✅")
        else:
            st.warning("Demo fallback mode", icon="⚠️")

        profile = st.session_state.get("student_profile")
        if profile and st.session_state.get("selected_career"):
            st.info(f"Career: {st.session_state['selected_career']}", icon="🎯")

        sim = st.session_state.get("simulation_result")
        if sim:
            task_count = len((sim.get("data") or {}).get("tasks") or [])
            submitted = st.session_state.get("simulation_submitted", False)
            label = f"Simulation: {task_count} tasks {'✓ submitted' if submitted else '(in progress)'}"
            st.info(label, icon="💼")

        assessment = st.session_state.get("assessment_results")
        if assessment:
            st.info(f"Assessment: {len(assessment)} task(s) scored", icon="📊")

        st.divider()
        if profile:
            if st.button("🔄  Reset Profile", use_container_width=True):
                _full_reset()
                st.rerun()

    return selected


def _full_reset() -> None:
    """Clear all session state (profile, career, simulation)."""
    for key in [
        "student_profile", "selected_career", "career_suggestions_result",
        "onboarding_completed", "simulation_result", "simulation_answers",
        "sim_active_task_index", "simulation_submitted",
        "assessment_results", "skill_gap",
    ]:
        st.session_state[key] = None if key not in (
            "simulation_answers",
        ) else {}
    st.session_state["onboarding_completed"] = False
    st.session_state["simulation_submitted"] = False
    st.session_state["sim_active_task_index"] = 0
    st.session_state["assessment_results"] = None
    st.session_state["skill_gap"] = None


# ---------------------------------------------------------------------------
# Section: Home / Dashboard
# ---------------------------------------------------------------------------


def _render_home() -> None:
    st.title("Welcome to PathSim 🧭")
    st.subheader("AI-Powered Career Simulation & Adaptive Learning Roadmap")
    st.write(
        "PathSim guides you from an open-ended career question to a personalised, "
        "structured learning plan — step by step."
    )
    st.divider()

    st.markdown("### Your Learning Flow")
    st.info(
        "**Profile** → Career suggestions → **Career Simulation** → "
        "Skill Assessment → Learning Roadmap → Progress tracking → Reassessment"
    )

    st.markdown("### Where Are You Now?")

    col1, col2, col3 = st.columns(3)

    profile_done = st.session_state.get("onboarding_completed") and st.session_state.get("selected_career")
    sim_done = bool(st.session_state.get("simulation_result"))
    sim_submitted = st.session_state.get("simulation_submitted", False)

    with col1:
        if profile_done:
            st.success(f"✅ Profile complete\n\n**{st.session_state['selected_career']}**")
        else:
            st.warning("⬜ Profile not set up")
        if st.button("Go to My Profile", use_container_width=True):
            _go_to("👤  My Profile")

    with col2:
        if sim_submitted:
            st.success("✅ Simulation submitted")
        elif sim_done:
            st.info("🔄 Simulation in progress")
        else:
            st.warning("⬜ Simulation not started")
        career_ready = profile_done
        if st.button("Go to Simulation", use_container_width=True, disabled=not career_ready):
            _go_to("💼  Career Simulation")
        if not career_ready:
            st.caption("Complete your profile first.")

    with col3:
        assessment_done = bool(st.session_state.get("assessment_results"))
        if assessment_done:
            st.success("✅ Assessment complete")
        elif sim_submitted:
            st.info("🔄 Ready for assessment")
        else:
            st.warning("⬜ Assessment not started")
        if st.button("Go to Assessment", use_container_width=True, disabled=not sim_submitted):
            _go_to("📊  Skill Assessment")
        if not sim_submitted:
            st.caption("Submit your simulation first.")

    st.divider()
    st.markdown("### Sections")
    st.markdown(
        "| Section | Status |\n"
        "|---|---|\n"
        "| 👤 My Profile | Phase 2 — available |\n"
        "| 💼 Career Simulation | Phase 3 — available |\n"
        "| 📊 Skill Assessment | Coming soon |\n"
        "| 🗺️ My Roadmap | Coming soon |\n"
        "| 📈 My Progress | Coming soon |"
    )


# ---------------------------------------------------------------------------
# Section: My Profile  (Phase 2 — unchanged logic)
# ---------------------------------------------------------------------------


def _render_onboarding_form() -> None:
    st.markdown("### Step 1 · Build Your Profile")
    st.write(
        "Tell us about your background, skills, and time commitment. "
        "If you already know your target career, select it directly; "
        "otherwise choose **I'm not sure** and PathSim will suggest 2–3 fitting paths."
    )

    existing = st.session_state.get("student_profile") or {}
    default_mode = (
        "I'm not sure"
        if existing.get("career_goal_input") == "I'm not sure"
        else "I already know my career goal"
    )

    goal_mode = st.radio(
        "Do you have a target career goal?",
        options=["I already know my career goal", "I'm not sure"],
        index=0 if default_mode == "I already know my career goal" else 1,
        horizontal=True,
    )

    with st.form("onboarding_form"):
        education_degree = st.text_input(
            "Education and degree",
            value=existing.get("education_degree", ""),
            placeholder="e.g., B.Tech Computer Science, B.A. Psychology, High School",
        )
        saved_year = existing.get("current_year", YEAR_OPTIONS[0])
        year_index = YEAR_OPTIONS.index(saved_year) if saved_year in YEAR_OPTIONS else 0
        current_year = st.selectbox("Current year", options=YEAR_OPTIONS, index=year_index)

        interests = st.text_area(
            "Interests",
            value=existing.get("interests", ""),
            placeholder="e.g., Data visualisation, healthcare apps, user research",
            height=80,
        )
        existing_skills = st.text_area(
            "Existing skills",
            value=existing.get("existing_skills", ""),
            placeholder="e.g., Python basics, Excel, Figma, SQL",
            height=80,
        )

        selected_preset = COMMON_CAREER_GOALS[0]
        custom_goal = ""
        if goal_mode == "I already know my career goal":
            saved_goal = existing.get("career_goal_input", "")
            if saved_goal in COMMON_CAREER_GOALS[:-1]:
                goal_index = COMMON_CAREER_GOALS.index(saved_goal)
            elif saved_goal and saved_goal != "I'm not sure":
                goal_index = len(COMMON_CAREER_GOALS) - 1
                custom_goal = saved_goal
            else:
                goal_index = 0
            selected_preset = st.selectbox(
                "Select your career goal", options=COMMON_CAREER_GOALS, index=goal_index
            )
            custom_goal = st.text_input(
                "Custom career goal (required if you chose 'Other')",
                value=custom_goal,
                placeholder="e.g., Bioinformatics Specialist",
            )
        else:
            st.info(
                "Career goal set to **I'm not sure**. "
                "Click Continue to get 2–3 tailored career suggestions."
            )

        weekly_hours = st.slider(
            "Weekly available hours", min_value=1, max_value=40,
            value=int(existing.get("weekly_hours", 8)),
        )
        saved_timeline = existing.get("target_timeline", TIMELINE_OPTIONS[1])
        tl_index = TIMELINE_OPTIONS.index(saved_timeline) if saved_timeline in TIMELINE_OPTIONS else 1
        target_timeline = st.selectbox("Target timeline", options=TIMELINE_OPTIONS, index=tl_index)

        submitted = st.form_submit_button("Continue →", type="primary")

    if not submitted:
        return

    if not education_degree.strip() or not interests.strip() or not existing_skills.strip():
        st.error("Please fill in education/degree, interests, and existing skills.")
        return

    if goal_mode == "I already know my career goal":
        chosen = (
            custom_goal.strip()
            if selected_preset == "Other (type my own)"
            else selected_preset
        )
        if not chosen:
            st.error("Please enter a custom career goal or switch to 'I'm not sure'.")
            return
        profile = {
            "education_degree": education_degree.strip(),
            "current_year": current_year,
            "interests": interests.strip(),
            "existing_skills": existing_skills.strip(),
            "career_goal_input": chosen,
            "weekly_hours": int(weekly_hours),
            "target_timeline": target_timeline,
            "selected_career": chosen,
            "selected_career_details": {"career_name": chosen, "selection_type": "direct"},
        }
        st.session_state.update({
            "student_profile": profile,
            "selected_career": chosen,
            "career_suggestions_result": None,
            "onboarding_completed": True,
            "simulation_result": None,
            "simulation_answers": {},
            "sim_active_task_index": 0,
            "simulation_submitted": False,
            "assessment_results": None,
            "skill_gap": None,
        })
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
        st.session_state.update({
            "student_profile": profile,
            "selected_career": None,
            "onboarding_completed": False,
            "assessment_results": None,
            "skill_gap": None,
        })
        with st.spinner("Generating tailored career suggestions…"):
            st.session_state["career_suggestions_result"] = suggest_careers_for_profile(profile)
        st.rerun()


def _render_career_suggestions() -> None:
    result = st.session_state["career_suggestions_result"]
    careers = result.get("data", {}).get("careers", [])

    st.markdown("### Step 2 · Suggested Career Paths")
    if result.get("ok"):
        st.success(result.get("label", "AI-generated (Gemini)"), icon="✅")
    else:
        st.warning("Demo Data — not live AI output.", icon="⚠️")
        if result.get("error"):
            st.caption(result["error"])

    for i, career in enumerate(careers, 1):
        with st.container(border=True):
            st.markdown(f"#### {i}. {career['career_name']}")
            st.markdown(f"**Why it may suit you:** {career['why_it_suits']}")
            st.markdown(f"**Typical entry-level work:** {career['typical_entry_level_work']}")
            st.markdown(f"**Example task:** {career['example_task']}")

    names = [c["career_name"] for c in careers]
    chosen_name = st.radio("Select one career path to continue:", options=names)

    col1, col2 = st.columns([1, 3])
    with col1:
        go = st.button("Continue →", type="primary")
    with col2:
        back = st.button("← Edit Profile")

    if back:
        st.session_state["career_suggestions_result"] = None
        st.rerun()

    if go:
        chosen_details = next(
            (c for c in careers if c["career_name"] == chosen_name),
            {"career_name": chosen_name},
        )
        profile = dict(st.session_state["student_profile"] or {})
        profile["selected_career"] = chosen_name
        profile["selected_career_details"] = chosen_details
        st.session_state.update({
            "student_profile": profile,
            "selected_career": chosen_name,
            "onboarding_completed": True,
            "simulation_result": None,
            "simulation_answers": {},
            "sim_active_task_index": 0,
            "simulation_submitted": False,
            "assessment_results": None,
            "skill_gap": None,
        })
        st.rerun()


def _render_profile_confirmation() -> None:
    profile = st.session_state.get("student_profile") or {}
    career = st.session_state.get("selected_career")

    st.success(f"Profile complete! Selected career: **{career}**", icon="✅")
    st.markdown("### Your Saved Profile")
    with st.container(border=True):
        st.markdown(f"**Career:** {career}")
        st.markdown(f"**Education:** {profile.get('education_degree', '')}")
        st.markdown(f"**Year:** {profile.get('current_year', '')}")
        st.markdown(f"**Interests:** {profile.get('interests', '')}")
        st.markdown(f"**Skills:** {profile.get('existing_skills', '')}")
        st.markdown(f"**Weekly hours:** {profile.get('weekly_hours', 0)}")
        st.markdown(f"**Timeline:** {profile.get('target_timeline', '')}")

    details = profile.get("selected_career_details") or {}
    if details.get("example_task"):
        with st.container(border=True):
            st.markdown("#### Career Snapshot")
            st.markdown(f"**Why it suits you:** {details.get('why_it_suits', '')}")
            st.markdown(f"**Typical work:** {details.get('typical_entry_level_work', '')}")
            st.markdown(f"**Example task:** {details.get('example_task', '')}")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Edit Profile", use_container_width=True):
            st.session_state["onboarding_completed"] = False
            st.rerun()
    with col2:
        if st.button("▶  Start Career Simulation", type="primary", use_container_width=True):
            _go_to("💼  Career Simulation")


def _render_profile_section() -> None:
    if st.session_state.get("onboarding_completed") and st.session_state.get("selected_career"):
        _render_profile_confirmation()
    elif st.session_state.get("career_suggestions_result") is not None:
        _render_career_suggestions()
    else:
        _render_onboarding_form()


# ---------------------------------------------------------------------------
# Section: Career Simulation  (Phase 3 — new)
# ---------------------------------------------------------------------------


def _render_simulation_section() -> None:
    st.markdown("## 💼 Career Simulation")

    profile = st.session_state.get("student_profile")
    career = st.session_state.get("selected_career")

    # Guard: profile must exist
    if not profile or not career:
        st.warning("Please complete your profile and select a career before starting the simulation.")
        if st.button("Go to My Profile →"):
            _go_to("👤  My Profile")
        return

    sim_result = st.session_state.get("simulation_result")
    submitted = st.session_state.get("simulation_submitted", False)

    # ── Generate tasks ───────────────────────────────────────────────────
    if sim_result is None:
        st.write(
            f"You will complete **2 realistic entry-level tasks** for a **{career}** role, "
            "then answer **3 short reflection questions**. Take your time — there is no timer."
        )
        if st.button("▶  Generate My Tasks", type="primary"):
            with st.spinner(f"Generating tasks for {career}…"):
                result = generate_simulation_tasks(career, profile)
            st.session_state["simulation_result"] = result
            st.session_state["simulation_answers"] = {}
            st.session_state["sim_active_task_index"] = 0
            st.session_state["simulation_submitted"] = False
            st.rerun()
        return

    # ── Data ─────────────────────────────────────────────────────────────
    sim_data = sim_result.get("data") or {}
    tasks = sim_data.get("tasks") or []
    questions = sim_data.get("reflection_questions") or []
    answers: dict = st.session_state.get("simulation_answers") or {}
    active_idx: int = st.session_state.get("sim_active_task_index", 0)

    # Source badge
    if sim_result.get("ok"):
        st.success(f"Source: {sim_result.get('label', 'AI-generated')}", icon="✅")
    else:
        st.warning("Demo Data — not live AI output.", icon="⚠️")
        if sim_result.get("error"):
            st.caption(sim_result["error"])

    if submitted:
        _render_simulation_review(tasks, questions, answers, career)
        return

    # ── Tab navigation ────────────────────────────────────────────────────
    # Build tab labels: one per task + one for questions
    task_labels = [f"Task {i+1}" for i in range(len(tasks))]
    all_labels = task_labels + ["Reflection Q&A"]

    # Clamp active index to valid range
    active_idx = min(active_idx, len(all_labels) - 1)
    st.session_state["sim_active_task_index"] = active_idx

    tabs = st.tabs(all_labels)

    # ── Task tabs ─────────────────────────────────────────────────────────
    for t_idx, (task, tab) in enumerate(zip(tasks, tabs)):
        with tab:
            task_id = task.get("task_id", f"T{t_idx+1}")
            _render_task_tab(task, task_id, t_idx, answers, len(tasks))

    # ── Reflection questions tab ──────────────────────────────────────────
    with tabs[-1]:
        _render_reflection_tab(questions, tasks, answers)


def _render_task_tab(
    task: dict,
    task_id: str,
    t_idx: int,
    answers: dict,
    total_tasks: int,
) -> None:
    """Render a single task with scenario, instructions, and answer box."""
    difficulty_colour = {
        "Beginner": "🟢",
        "Beginner-Intermediate": "🟡",
        "Beginner–Intermediate": "🟡",
        "Intermediate": "🟠",
    }.get(task.get("difficulty", ""), "🔵")

    st.markdown(
        f"### {task.get('title', f'Task {t_idx+1}')}  "
        f"{difficulty_colour} {task.get('difficulty', '')}"
    )

    with st.expander("📋 Scenario", expanded=True):
        st.write(task.get("scenario", ""))

    with st.expander("📌 Instructions", expanded=True):
        st.markdown(task.get("instructions", ""))

    with st.expander("🎯 Skills tested"):
        for skill in task.get("skills_tested") or []:
            st.markdown(f"- {skill}")

    with st.expander("✅ Evaluation criteria"):
        for criterion in task.get("evaluation_criteria") or []:
            st.markdown(f"- {criterion}")

    with st.expander("💡 Expected output (read after answering)"):
        st.info(task.get("expected_output", ""))

    st.markdown("#### Your Answer")
    answer_key = f"answer_{task_id}"
    current_answer = answers.get(task_id, "")
    new_answer = st.text_area(
        label=f"Your answer for {task.get('title', task_id)}",
        value=current_answer,
        height=200,
        placeholder="Write your answer here. Be as detailed as you can.",
        key=answer_key,
        label_visibility="collapsed",
    )

    # Save answer immediately whenever it changes
    if new_answer != current_answer:
        st.session_state["simulation_answers"][task_id] = new_answer

    answered = bool(new_answer.strip())
    if answered:
        st.success("Answer saved ✓", icon="💾")
    else:
        st.caption("Your answer will be saved automatically as you type.")


def _render_reflection_tab(
    questions: list[str],
    tasks: list[dict],
    answers: dict,
) -> None:
    """Render 3 reflection questions and handle final submission."""
    st.markdown("### Reflection Questions")
    st.write(
        "These short questions ask you to think like a professional in this role. "
        "There are no right or wrong answers — write what you genuinely think."
    )

    for q_idx, question in enumerate(questions):
        q_key = f"q_{q_idx}"
        st.markdown(f"**Q{q_idx+1}.** {question}")
        current = answers.get(q_key, "")
        new_val = st.text_area(
            label=f"Answer to Q{q_idx+1}",
            value=current,
            height=120,
            placeholder="Your answer…",
            key=f"reflect_{q_idx}",
            label_visibility="collapsed",
        )
        if new_val != current:
            st.session_state["simulation_answers"][q_key] = new_val
        st.divider()

    # Check which tasks are answered
    unanswered_tasks = [
        f"Task {i+1} ({t.get('title', '')})"
        for i, t in enumerate(tasks)
        if not answers.get(t.get("task_id", f"T{i+1}"), "").strip()
    ]

    if unanswered_tasks:
        st.warning(
            "Please answer all tasks before submitting: " + ", ".join(unanswered_tasks)
        )

    submit_disabled = bool(unanswered_tasks)
    if st.button(
        "✅  Submit Simulation", type="primary", disabled=submit_disabled,
        use_container_width=True,
    ):
        st.session_state["simulation_submitted"] = True
        st.rerun()


def _render_simulation_review(
    tasks: list[dict],
    questions: list[str],
    answers: dict,
    career: str,
) -> None:
    """Show submitted answers for review. No scoring yet."""
    st.success(f"Simulation submitted! Your answers for **{career}** are saved.", icon="✅")
    st.info(
        "Skill assessment and scoring will be added in the next phase. "
        "Your answers are stored in `st.session_state` and will be used for assessment."
    )

    st.markdown("### Your Task Answers")
    for i, task in enumerate(tasks):
        task_id = task.get("task_id", f"T{i+1}")
        with st.expander(f"Task {i+1}: {task.get('title', task_id)}", expanded=True):
            st.markdown(f"**Scenario:** {task.get('scenario', '')}")
            st.markdown("**Your answer:**")
            answer = answers.get(task_id, "")
            if answer.strip():
                st.write(answer)
            else:
                st.caption("No answer recorded.")
            st.markdown("**Expected output (reference):**")
            st.info(task.get("expected_output", ""))

    st.markdown("### Your Reflection Answers")
    for q_idx, question in enumerate(questions):
        st.markdown(f"**Q{q_idx+1}.** {question}")
        answer = answers.get(f"q_{q_idx}", "")
        if answer.strip():
            st.write(answer)
        else:
            st.caption("No answer recorded.")
        st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Revise Answers", use_container_width=True):
            st.session_state["simulation_submitted"] = False
            st.rerun()
    with col2:
        if st.button(
            "▶  Go to Skill Assessment",
            type="primary",
            use_container_width=True,
        ):
            _go_to("📊  Skill Assessment")


# ---------------------------------------------------------------------------
# Section: Skill Assessment  (Phase 4 — new)
# ---------------------------------------------------------------------------


def _score_badge(score: int) -> str:
    """Return an emoji label for a score band."""
    if score >= 70:
        return "🟢 Strong"
    if score >= 45:
        return "🟡 Developing"
    if score > 0:
        return "🔴 Needs work"
    return "⚫ No evidence"


def _render_assessment_section() -> None:
    st.markdown("## 📊 Skill Assessment")

    career = st.session_state.get("selected_career")
    sim_result = st.session_state.get("simulation_result")
    answers = st.session_state.get("simulation_answers") or {}
    submitted = st.session_state.get("simulation_submitted", False)

    # Guard: need a submitted simulation
    if not career or not sim_result or not submitted:
        st.warning(
            "Please complete and submit your Career Simulation before accessing Skill Assessment."
        )
        if st.button("Go to Career Simulation →"):
            _go_to("💼  Career Simulation")
        return

    tasks = (sim_result.get("data") or {}).get("tasks") or []
    assessment_results = st.session_state.get("assessment_results")

    # ── Run assessment if not already done ───────────────────────────────
    if assessment_results is None:
        st.write(
            "PathSim will now score your answers against the **predefined rubric** "
            "for each task. Scores are **diagnostic estimates** to help you identify "
            "learning priorities — they are not scientifically validated aptitude scores."
        )
        if st.button("▶  Run Assessment", type="primary"):
            with st.spinner("Scoring your answers against the task rubrics…"):
                results = assess_all_tasks(tasks, answers, career)
                gap = compute_skill_gap(results, career)
            st.session_state["assessment_results"] = results
            st.session_state["skill_gap"] = gap
            st.rerun()
        return

    gap_data = st.session_state.get("skill_gap") or {}

    # ── Overall feedback ─────────────────────────────────────────────────
    st.markdown("### Overall Feedback")

    # Collect all skill scores for a summary average
    all_scores = [
        entry["score"]
        for r in assessment_results
        for entry in (r.get("data") or {}).get("skill_scores") or []
    ]
    avg = round(sum(all_scores) / len(all_scores)) if all_scores else 0

    col_a, col_b = st.columns([1, 3])
    with col_a:
        st.metric("Average diagnostic score", f"{avg} / 100")
        st.caption("Diagnostic estimate only — not a validated aptitude score.")
    with col_b:
        last_feedback = ""
        for r in reversed(assessment_results):
            fb = (r.get("data") or {}).get("overall_feedback", "")
            if fb:
                last_feedback = fb
                break
        if last_feedback:
            with st.container(border=True):
                st.write(last_feedback)

    # Source badge
    for r in assessment_results:
        if not r.get("ok"):
            st.warning(
                f"Assessment source: {r.get('label', 'Demo Data')} — not live AI output.",
                icon="⚠️",
            )
            break

    st.divider()

    # ── Per-task skill scores ─────────────────────────────────────────────
    st.markdown("### Task-by-Task Skill Scores")

    for r in assessment_results:
        task_title = r.get("task_title", r.get("task_id", "Task"))
        with st.expander(f"**{task_title}**", expanded=True):
            data = r.get("data") or {}
            skill_scores = data.get("skill_scores") or []

            if not skill_scores:
                st.caption("No skill scores available for this task.")
                continue

            for entry in skill_scores:
                score = int(entry.get("score", 0))
                badge = _score_badge(score)
                with st.container(border=True):
                    c1, c2 = st.columns([1, 4])
                    with c1:
                        st.metric(
                            label=entry.get("skill_name", "Skill"),
                            value=f"{score}/100",
                            help="Diagnostic estimate. Not a validated aptitude score.",
                        )
                        st.caption(badge)
                    with c2:
                        evidence = entry.get("evidence", "")
                        explanation = entry.get("explanation", "")
                        missing = entry.get("what_was_missing", "")
                        improvement = entry.get("improvement", "")
                        if evidence:
                            st.markdown(f"**Evidence:** {evidence}")
                        if explanation:
                            st.markdown(f"**Why this score:** {explanation}")
                        if missing:
                            st.markdown(f"**What was missing:** {missing}")
                        if improvement:
                            st.info(f"💡 **Improvement tip:** {improvement}", icon="💡")

            # Strengths + priorities for this task
            strengths = data.get("demonstrated_strengths") or []
            priorities = data.get("priority_improvements") or []
            if strengths:
                st.markdown("**Demonstrated strengths:**")
                for s in strengths:
                    st.markdown(f"  ✅ {s}")
            if priorities:
                st.markdown("**Priority improvements:**")
                for p in priorities:
                    st.markdown(f"  🎯 {p}")

    st.divider()

    # ── Skill-gap analysis ────────────────────────────────────────────────
    st.markdown("### Skill-Gap Analysis")
    st.caption(
        f"Comparing your demonstrated scores with **illustrative entry-level expectations** "
        f"for a **{career}** role. These are configurable example thresholds — "
        "not universal industry benchmarks."
    )

    gaps = gap_data.get("gaps") or []
    top_gaps = gap_data.get("top_gaps") or []
    strongest = gap_data.get("strongest_skills") or []

    # ── Chart: demonstrated vs required ──────────────────────────────────
    if gaps:
        chart_skills = [g["skill"] for g in gaps]
        demo_scores = [g["demonstrated"] for g in gaps]
        req_scores = [g["required"] for g in gaps]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Your demonstrated score",
            x=chart_skills,
            y=demo_scores,
            marker_color="#4A90D9",
        ))
        fig.add_trace(go.Bar(
            name="Illustrative role expectation",
            x=chart_skills,
            y=req_scores,
            marker_color="#E8A838",
            opacity=0.7,
        ))
        fig.update_layout(
            barmode="group",
            title=f"Demonstrated vs Expected Skills — {career}",
            xaxis_title="Skill",
            yaxis_title="Score (0–100)",
            yaxis_range=[0, 110],
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=420,
            xaxis_tickangle=-30,
        )
        fig.add_annotation(
            text="Note: Expected levels are illustrative examples, not validated benchmarks.",
            xref="paper", yref="paper", x=0, y=-0.35,
            showarrow=False, font=dict(size=11, color="grey"),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Top gaps ─────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 🔴 Top Priority Gaps")
        if top_gaps:
            for g in top_gaps:
                gap_size = g["gap"]
                st.markdown(
                    f"**{g['skill']}**  \n"
                    f"Your score: {g['demonstrated']} · Expected: {g['required']} · "
                    f"Gap: **{gap_size} points**"
                )
                st.progress(min(g["demonstrated"], 100) / 100)
        else:
            st.success("No significant skill gaps found — you meet or exceed all illustrated expectations!")

    with col2:
        st.markdown("#### 🟢 Your Strongest Skills")
        if strongest:
            for g in strongest:
                st.markdown(
                    f"**{g['skill']}**  \n"
                    f"Your score: {g['demonstrated']} · Expected: {g['required']}"
                )
                st.progress(min(g["demonstrated"], 100) / 100)
        else:
            st.caption("No demonstrated skills to highlight yet.")

    st.divider()

    col_r, col_n = st.columns(2)
    with col_r:
        if st.button("🔄  Re-run Assessment", use_container_width=True):
            st.session_state["assessment_results"] = None
            st.session_state["skill_gap"] = None
            st.rerun()
    with col_n:
        st.button(
            "▶  Go to My Roadmap (coming soon)",
            use_container_width=True,
            disabled=True,
        )


# ---------------------------------------------------------------------------
# Coming-soon placeholder
# ---------------------------------------------------------------------------


def _render_coming_soon(section_name: str) -> None:
    st.markdown(f"## {section_name}")
    st.info(
        f"**{section_name}** will be implemented in an upcoming phase. "
        "Complete your profile and career simulation first to unlock this section.",
        icon="🔜",
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    st.set_page_config(
        page_title="PathSim — Career Simulation & Learning Roadmap",
        page_icon="🧭",
        layout="wide",
    )
    _init_session_state()
    section = _render_sidebar()

    if section == "🏠  Home / Dashboard":
        _render_home()
    elif section == "👤  My Profile":
        st.markdown("## 👤 My Profile")
        _render_profile_section()
    elif section == "💼  Career Simulation":
        _render_simulation_section()
    elif section == "📊  Skill Assessment":
        _render_assessment_section()
    elif section == "🗺️  My Roadmap":
        _render_coming_soon("🗺️ My Roadmap")
    elif section == "📈  My Progress":
        _render_coming_soon("📈 My Progress")


if __name__ == "__main__":
    main()

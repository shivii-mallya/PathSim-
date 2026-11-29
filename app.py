"""Streamlit entry point for PathSim (Foundation & Welcome Screen)."""

import streamlit as st

from ai_helper import generate_structured_json, is_api_key_configured


def render_welcome_screen() -> None:
    """Render the clean PathSim foundation welcome screen."""
    st.set_page_config(
        page_title="PathSim — Career Simulation & Learning Roadmap",
        page_icon="🧭",
        layout="centered",
    )

    st.title("PathSim")
    st.subheader("AI-Powered Career Simulation & Adaptive Learning Roadmap")
    st.write(
        "Welcome to **PathSim**. This platform helps students explore career paths "
        "through realistic simulated tasks, diagnostic skill assessments, and "
        "adaptive learning roadmaps."
    )

    st.divider()

    st.markdown("### Planned Learning Flow")
    st.info(
        "Profile → Career suggestions → Career tasks → Student answers → "
        "Assessment → Skill gaps → Roadmap → Progress → Reassessment → Re-plan"
    )
    st.caption(
        "Current milestone: Project foundation and reusable AI helper. "
        "Career simulation features will be added in upcoming phases."
    )

    st.divider()

    st.markdown("### AI Helper Status")
    if is_api_key_configured():
        st.success("Gemini API key detected in `.env`. Live structured AI responses are enabled.")
    else:
        st.warning(
            "No `GEMINI_API_KEY` configured in `.env`. PathSim will safely use "
            "clearly labelled sample fallback responses."
        )

    if st.button("Test Reusable AI Helper"):
        diagnostic_schema = {
            "type": "OBJECT",
            "properties": {
                "status": {"type": "STRING"},
                "welcome_note": {"type": "STRING"},
            },
            "required": ["status", "welcome_note"],
        }
        sample_fallback = {
            "status": "demo_ready",
            "welcome_note": "Sample fallback response: PathSim foundation is running without a live Gemini API call.",
        }

        with st.spinner("Checking structured JSON helper..."):
            result = generate_structured_json(
                prompt=(
                    "Return a readiness status ('ready') and a short encouraging "
                    "one-sentence welcome note for a student opening PathSim."
                ),
                expected_schema=diagnostic_schema,
                sample_fallback=sample_fallback,
            )

        if result["ok"]:
            st.success(f"Source: {result['label']}")
        else:
            st.warning(f"Source: {result['label']}")
            if result["error"]:
                st.caption(result["error"])

        st.json(result["data"])


if __name__ == "__main__":
    render_welcome_screen()

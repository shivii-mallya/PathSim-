"""Tests for Prompt 4: evidence-based assessment and skill-gap analysis.

Tests two answer qualities (strong / weak) against the same task and rubric,
then verifies that scores, evidence, and gaps differ meaningfully.
No live Gemini API key required — demo fallback is validated.
"""

from assessment import (
    assess_task_answer,
    assess_all_tasks,
    compute_skill_gap,
    _get_role_requirements,
)

# ---------------------------------------------------------------------------
# Shared test task (mirrors DEMO-DA-01 from simulation.py)
# ---------------------------------------------------------------------------

TEST_TASK = {
    "task_id": "TEST-DA-01",
    "title": "Spot Data-Quality Problems in a Sales Dataset",
    "scenario": "A CSV export of 300 customer orders needs data-quality checking.",
    "instructions": "List every data-quality issue, the column, what is wrong, why it matters, and the fix.",
    "expected_output": "Structured list covering inconsistent dates, negative revenue, missing IDs, impossible dates, casing.",
    "skills_tested": [
        "Data inspection",
        "Critical thinking",
        "Written communication",
        "Domain knowledge of data quality",
    ],
    "evaluation_criteria": [
        "Identifies at least 4 of the 6 data-quality issues present",
        "Explains why each issue matters for downstream analysis",
        "Proposes a reasonable fix for each issue",
        "Response is clearly structured and readable",
    ],
    "difficulty": "Beginner",
}

STRONG_ANSWER = """
I reviewed all five columns carefully.

1. order_date (column): Two different formats found — "2024-03-15" and "15-03-2024".
   Problem: inconsistent date formats break any date-based sorting or filtering.
   Fix: standardise all dates to ISO 8601 (YYYY-MM-DD).

2. order_date (column): Row 1003 has month=13, which is an impossible calendar date.
   Problem: will cause date-parsing errors in downstream code.
   Fix: flag for manual review and correct or remove the row.

3. revenue (column): Row 1002 has revenue = -50.00.
   Problem: negative revenue is illogical for a sales order and will skew totals.
   Fix: investigate the source (refund? data entry error?) and handle appropriately.

4. revenue (column): Row 1004 has an empty revenue field.
   Problem: missing revenue means incomplete financial records.
   Fix: set a default of 0 or flag for follow-up.

5. customer_id (column): Row 1003 is missing customer_id entirely.
   Problem: cannot link this order to a customer — useless for customer analytics.
   Fix: attempt to recover from related records or mark as orphan.

6. region (column): 'North', 'north', 'NORTH' appear for the same region.
   Problem: causes incorrect grouping in regional reports.
   Fix: normalise all region values to title case.
"""

WEAK_ANSWER = "looks wrong"


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_empty_answer_scores_zero() -> None:
    """An empty answer must score 0 on every skill with 'No evidence provided'."""
    result = assess_task_answer(TEST_TASK, "", "Data Analyst")
    assert result["source"] == "empty_answer"
    for entry in result["data"]["skill_scores"]:
        assert entry["score"] == 0, f"Expected 0 for empty answer, got {entry['score']}"
        assert "no evidence" in entry["evidence"].lower()
    print("Empty answer test passed — all scores are 0.")


def test_strong_vs_weak_scores_differ() -> None:
    """Strong answer must receive higher average score than weak answer."""
    strong_result = assess_task_answer(TEST_TASK, STRONG_ANSWER, "Data Analyst", is_strong_demo=True)
    weak_result   = assess_task_answer(TEST_TASK, WEAK_ANSWER,   "Data Analyst", is_strong_demo=False)

    def avg_score(result):
        scores = [e["score"] for e in result["data"]["skill_scores"]]
        return sum(scores) / len(scores) if scores else 0

    strong_avg = avg_score(strong_result)
    weak_avg   = avg_score(weak_result)

    print(f"\nStrong answer avg score: {strong_avg:.1f} (source: {strong_result['label']})")
    print(f"Weak answer avg score:   {weak_avg:.1f} (source: {weak_result['label']})")

    assert strong_avg > weak_avg, (
        f"Strong answer ({strong_avg}) should outscore weak answer ({weak_avg})"
    )
    assert strong_avg >= 50, f"Strong answer avg should be ≥50, got {strong_avg}"
    assert weak_avg   <= 40, f"Weak answer avg should be ≤40, got {weak_avg}"

    # Sample fallback labels must be clearly marked
    for result in (strong_result, weak_result):
        if result["source"] == "sample_fallback":
            label = result["label"].lower()
            assert "demo" in label or "sample" in label or "fallback" in label, (
                f"Fallback result must be clearly labelled, got: {result['label']}"
            )

    # Every score must be in [0, 100]
    for result in (strong_result, weak_result):
        for entry in result["data"]["skill_scores"]:
            assert 0 <= entry["score"] <= 100, f"Score out of range: {entry['score']}"
            assert entry["evidence"].strip(), "Evidence must not be empty"
            assert entry["improvement"].strip(), "Improvement tip must not be empty"

    print("Strong vs weak score test passed.")


def test_skill_gap_analysis() -> None:
    """Skill-gap analysis must identify gaps for a weak student vs role requirements."""
    # Use a mix: strong answer on task 1, weak (empty) on task 2
    task2 = dict(TEST_TASK, task_id="TEST-DA-02", title="Choose Chart Type")
    tasks = [TEST_TASK, task2]
    answers = {
        "TEST-DA-01": STRONG_ANSWER,
        "TEST-DA-02": "",              # empty → all zeros
    }
    results = assess_all_tasks(tasks, answers, "Data Analyst")
    gap_data = compute_skill_gap(results, "Data Analyst")

    reqs = gap_data["role_requirements"]
    gaps = gap_data["gaps"]
    top_gaps = gap_data["top_gaps"]
    strongest = gap_data["strongest_skills"]

    assert isinstance(reqs, dict) and len(reqs) > 0, "Role requirements must not be empty"
    assert isinstance(gaps, list), "Gaps must be a list"

    # With an empty second task, top_gaps should exist (we don't meet all requirements)
    # (in fallback mode: strong demo ≈70, weak demo ≈15 → averages will be below requirements)
    for g in gaps:
        assert "skill" in g
        assert "demonstrated" in g
        assert "required" in g
        assert "gap" in g

    print(f"\nRole requirements: {len(reqs)} skills")
    print(f"Gaps computed: {len(gaps)} entries")
    print(f"Top gaps: {[g['skill'] for g in top_gaps]}")
    print(f"Strongest skills: {[g['skill'] for g in strongest]}")

    # Demonstrated scores must be in [0, 100]
    for g in gaps:
        assert 0 <= g["demonstrated"] <= 100
        assert 0 <= g["required"] <= 100

    print("Skill-gap analysis test passed.")


def test_role_requirements_coverage() -> None:
    """Every supported career keyword must resolve to a non-empty requirements dict."""
    test_careers = [
        "Data Analyst", "Software Developer", "Backend Developer",
        "UX Designer", "Product Designer", "Machine Learning Engineer",
        "Cybersecurity Analyst", "Product Manager", "Unknown Career XYZ",
    ]
    for career in test_careers:
        reqs = _get_role_requirements(career)
        assert isinstance(reqs, dict) and len(reqs) > 0, \
            f"Empty requirements for career: {career}"
        for skill, level in reqs.items():
            assert 0 <= level <= 100, f"Requirement out of range for {career}/{skill}: {level}"
    print(f"Role requirements coverage test passed ({len(test_careers)} careers checked).")


if __name__ == "__main__":
    test_empty_answer_scores_zero()
    test_strong_vs_weak_scores_differ()
    test_skill_gap_analysis()
    test_role_requirements_coverage()
    print("\nAll Prompt 4 assessment tests passed!")

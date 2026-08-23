from typing import TypedDict

from matcher import calculate_match

# Curated resource per skill — expand as you add more skills to SKILL_ALIASES.
# Falls back to a generic search link if a skill isn't in this map.
SKILL_RESOURCES: dict[str, str] = {
    "python": "https://docs.python.org/3/tutorial/",
    "docker": "https://docs.docker.com/get-started/",
    "aws": "https://aws.amazon.com/getting-started/",
    "sql": "https://www.w3schools.com/sql/",
    "fastapi": "https://fastapi.tiangolo.com/tutorial/",
    "react": "https://react.dev/learn",
    "kubernetes": "https://kubernetes.io/docs/tutorials/",
    "tensorflow": "https://www.tensorflow.org/tutorials",
    "pytorch": "https://pytorch.org/tutorials/",
    "airflow": "https://airflow.apache.org/docs/apache-airflow/stable/tutorial/",
    "mlflow": "https://mlflow.org/docs/latest/getting-started/",
}

# Skills considered foundational/high-priority when missing, vs. tools that
# are typically easier to pick up on the job. Tune this as your judgment of
# the market develops — it's inherently a bit subjective.
HIGH_PRIORITY_SKILLS = {
    "python", "sql", "machine learning", "deep learning",
    "natural language processing", "java",
}


class Recommendation(TypedDict):
    skill: str
    priority: str  # "High" or "Standard"
    resource: str
    message: str


def generate_recommendations(resume_text: str, job_text: str) -> list[Recommendation]:
    """
    Generate prioritized learning recommendations for skills the job
    requires but the resume doesn't show, each paired with a real
    learning resource.

    Args:
        resume_text: Raw or cleaned resume text.
        job_text: Raw or cleaned job description text.

    Returns:
        List of recommendations, high-priority skills first, then
        alphabetically within each priority tier.
    """
    result = calculate_match(resume_text, job_text)
    missing_skills = result["missing_skills"]

    recommendations: list[Recommendation] = []
    for skill in missing_skills:
        is_high_priority = skill in HIGH_PRIORITY_SKILLS
        resource = SKILL_RESOURCES.get(
            skill, f"https://www.google.com/search?q={skill.replace(' ', '+')}+tutorial"
        )
        recommendations.append(
            Recommendation(
                skill=skill,
                priority="High" if is_high_priority else "Standard",
                resource=resource,
                message=(
                    f"{'Prioritize' if is_high_priority else 'Consider learning'} "
                    f"{skill} — listed as required for this role."
                ),
            )
        )

    # High priority first, alphabetical within each tier
    recommendations.sort(key=lambda r: (r["priority"] != "High", r["skill"]))
    return recommendations


def print_recommendations(recommendations: list[Recommendation]) -> None:
    """Print recommendations grouped by priority."""
    print("\n===== SKILL RECOMMENDATIONS =====\n")
    if not recommendations:
        print("No missing skills found. Great job!")
        return

    for index, rec in enumerate(recommendations, start=1):
        tag = "🔴 HIGH" if rec["priority"] == "High" else "⚪ STANDARD"
        print(f"{index}. [{tag}] {rec['message']}")
        print(f"   Resource: {rec['resource']}\n")


if __name__ == "__main__":
    resume = """
    Computer Science student with experience in
    Python, Machine Learning, SQL and FastAPI.
    """
    job_description = """
    Machine Learning Intern required skills:
    Python, Machine Learning, SQL, Docker and AWS.
    """
    recommendations = generate_recommendations(resume, job_description)
    print_recommendations(recommendations)
from typing import TypedDict

from matcher import calculate_match
from semantic_matcher import calculate_semantic_similarity

# Default weights for the final score. Must sum to 1.0.
DEFAULT_SKILL_WEIGHT = 0.60
DEFAULT_SEMANTIC_WEIGHT = 0.40


class FinalMatchResult(TypedDict):
    final_score: float
    skill_score: float
    semantic_score: float
    rating: str
    matched_skills: list[str]
    missing_skills: list[str]
    extra_skills: list[str]


def _rating_for_score(score: float) -> str:
    """Map a numeric score to a human-readable rating band."""
    if score >= 80:
        return "Strong Match"
    if score >= 60:
        return "Good Match"
    if score >= 40:
        return "Partial Match"
    return "Weak Match"


def calculate_final_match(
    resume_text: str,
    job_text: str,
    skill_weight: float = DEFAULT_SKILL_WEIGHT,
    semantic_weight: float = DEFAULT_SEMANTIC_WEIGHT,
) -> FinalMatchResult:
    """
    Calculate the final resume-job match score by combining skill-based
    matching and semantic similarity.

    Args:
        resume_text: Raw or cleaned resume text.
        job_text: Raw or cleaned job description text.
        skill_weight: Weight given to keyword skill matching (0-1).
        semantic_weight: Weight given to semantic similarity (0-1).

    Returns:
        FinalMatchResult with the blended score, both component scores,
        a rating label, and the skill breakdown.

    Raises:
        ValueError: If weights don't sum to 1.0 (within floating-point tolerance).
    """
    if abs((skill_weight + semantic_weight) - 1.0) > 1e-9:
        raise ValueError(
            f"skill_weight + semantic_weight must equal 1.0, "
            f"got {skill_weight} + {semantic_weight} = {skill_weight + semantic_weight}"
        )

    skill_result = calculate_match(resume_text, job_text)
    skill_score = skill_result["match_score"]

    semantic_score = calculate_semantic_similarity(resume_text, job_text)

    final_score = round(skill_score * skill_weight + semantic_score * semantic_weight, 2)

    return FinalMatchResult(
        final_score=final_score,
        skill_score=skill_score,
        semantic_score=semantic_score,
        rating=_rating_for_score(final_score),
        matched_skills=skill_result["matched_skills"],
        missing_skills=skill_result["missing_skills"],
        extra_skills=skill_result["extra_skills"],
    )


def print_final_report(result: FinalMatchResult) -> None:
    """Display the final matching report."""
    print("\n================================")
    print("       RESUME JOB MATCH")
    print("================================\n")
    print(f"Final Match Score: {result['final_score']}%  ({result['rating']})")
    print(f"\nSkill Match: {result['skill_score']}%")
    print(f"Semantic Similarity: {result['semantic_score']}%")

    for label, key, symbol in [
        ("Matched Skills", "matched_skills", "✓"),
        ("Missing Skills", "missing_skills", "✗"),
        ("Extra Skills", "extra_skills", "+"),
    ]:
        print(f"\n{label}:")
        skills = result[key]
        if skills:
            for skill in skills:
                print(f"  {symbol} {skill}")
        else:
            print("  None")


if __name__ == "__main__":
    resume = """
    Computer Science student and Python developer.
    Experienced in Python, Machine Learning,
    SQL, FastAPI, React and Git.
    Built machine learning projects using
    scikit-learn and pandas.
    """
    job_description = """
    We are looking for a Machine Learning Intern.
    Required skills:
    Python, Machine Learning, SQL,
    scikit-learn, Docker and AWS.
    The candidate should understand machine
    learning algorithms and be able to build
    predictive models using Python.
    """
    result = calculate_final_match(resume, job_description)
    print_final_report(result)
    
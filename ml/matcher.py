from typing import TypedDict

from skill_extractor import extract_skills
from text_preprocessor import clean_text


class MatchResult(TypedDict):
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    extra_skills: list[str]


def calculate_match(resume_text: str, job_text: str) -> MatchResult:
    """
    Compare resume skills against job description skills.

    This is the keyword-overlap baseline.
    Semantic similarity will be added later using
    Sentence Transformers.
    """

    # Clean the raw text before extracting skills
    cleaned_resume = clean_text(resume_text)
    cleaned_job = clean_text(job_text)

    # Extract skills
    resume_skills = set(extract_skills(cleaned_resume))
    job_skills = set(extract_skills(cleaned_job))

    # If the job contains no recognized skills
    if not job_skills:
        return {
            "match_score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "extra_skills": sorted(resume_skills),
        }

    # Skills present in both resume and job
    matched_skills = resume_skills & job_skills

    # Required job skills missing from resume
    missing_skills = job_skills - resume_skills

    # Resume skills that aren't required by this job
    extra_skills = resume_skills - job_skills

    # Calculate percentage
    match_score = round(
        (len(matched_skills) / len(job_skills)) * 100,
        2
    )

    return {
        "match_score": match_score,
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "extra_skills": sorted(extra_skills),
    }


def print_match_report(result: MatchResult) -> None:
    """Print a readable match report."""

    print(f"Match Score: {result['match_score']}%\n")

    print("Matched Skills:")

    if result["matched_skills"]:
        for skill in result["matched_skills"]:
            print(f"  ✓ {skill}")
    else:
        print("  None")

    print("\nMissing Skills (required by job, not found on resume):")

    if result["missing_skills"]:
        for skill in result["missing_skills"]:
            print(f"  ✗ {skill}")
    else:
        print("  None")

    print("\nExtra Skills (on resume, not required by this job):")

    if result["extra_skills"]:
        for skill in result["extra_skills"]:
            print(f"  + {skill}")
    else:
        print("  None")


if __name__ == "__main__":

    resume = """
    Python developer with experience in Machine Learning,
    SQL, FastAPI and React.
    """

    job_description = """
    We are looking for a Python developer with experience in
    Machine Learning, SQL, FastAPI, Docker and AWS.
    """

    result = calculate_match(resume, job_description)

    print("\n===== JOB MATCH RESULT =====\n")

    print_match_report(result)
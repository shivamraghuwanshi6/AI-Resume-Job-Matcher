import re
from functools import lru_cache

# Canonical skill -> list of aliases/variants that should also match.
# Expand this as the project develops.
SKILL_ALIASES: dict[str, list[str]] = {
    "python": [],
    "java": [],
    "c++": [],
    "c#": [],
    "javascript": ["js"],
    "typescript": ["ts"],
    "html": [],
    "css": [],
    "react": ["reactjs", "react.js"],
    "node.js": ["nodejs", "node"],
    "fastapi": [],
    "flask": [],
    "django": [],
    "sql": [],
    "mysql": [],
    "postgresql": ["postgres"],
    "mongodb": ["mongo"],
    "machine learning": ["ml"],
    "deep learning": ["dl"],
    "artificial intelligence": ["ai"],
    "natural language processing": ["nlp"],
    "pandas": [],
    "numpy": [],
    "scikit-learn": ["sklearn"],
    "tensorflow": [],
    "pytorch": [],
    "docker": [],
    "kubernetes": ["k8s"],
    "aws": [],
    "azure": [],
    "gcp": [],
    "git": [],
    "github": [],
    "linux": [],
    "mlflow": [],
    "airflow": [],
}


def _build_patterns() -> dict[str, re.Pattern]:
    """Build one compiled regex per skill, mapping every alias back to its canonical name."""
    patterns = {}
    for canonical, aliases in SKILL_ALIASES.items():
        variants = [canonical] + aliases
        # Match any variant, longest first so "node.js" isn't shadowed by a shorter alias
        variants.sort(key=len, reverse=True)
        alternation = "|".join(re.escape(v) for v in variants)
        pattern = re.compile(rf"(?<!\w)(?:{alternation})(?!\w)")
        patterns[canonical] = pattern
    return patterns


# Built once at import time, not on every function call
_SKILL_PATTERNS = _build_patterns()


def extract_skills(text: str) -> list[str]:
    """
    Extract known technical skills from text, matching canonical names and aliases.

    Args:
        text: Cleaned resume or job description text.

    Returns:
        Sorted list of canonical skill names found in the text (deduplicated).
    """
    if not text:
        return []

    text = text.lower()
    found = {
        canonical
        for canonical, pattern in _SKILL_PATTERNS.items()
        if pattern.search(text)
    }
    return sorted(found)


if __name__ == "__main__":
    sample_text = """
    I am a Computer Science student with experience in
    Python, ML, SQL, FastAPI, ReactJS, Docker,
    GitHub and AWS.
    """
    skills = extract_skills(sample_text)
    print("\n===== DETECTED SKILLS =====\n")
    for skill in skills:
        print(f"✓ {skill}")
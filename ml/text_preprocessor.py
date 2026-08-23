import re
import unicodedata


# Regex patterns compiled once at module load — avoids recompiling on every call
_WHITESPACE_CHARS = re.compile(r"[\n\t\r]+")
_SEPARATOR_PUNCT = re.compile(r"[,;•·|]+")          # things that should become a space
_DISALLOWED_CHARS = re.compile(r"[^a-z0-9+#./\- ]")  # keep letters, digits, tech symbols
_MULTI_SPACE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """
    Clean extracted resume/job description text for NLP processing.

    Steps:
    1. Normalize Unicode (accented chars -> ASCII equivalents where possible)
    2. Convert to lowercase
    3. Collapse newlines/tabs into spaces
    4. Convert separator punctuation (commas, bullets, pipes) into spaces
       so multi-item lists don't get glued together
    5. Strip remaining disallowed characters, keeping tech symbols (+, #, ., /, -)
    6. Normalize repeated whitespace

    Args:
        text: Raw extracted text.

    Returns:
        Cleaned, lowercase, single-spaced text. Empty string if input is empty.
    """
    if not text:
        return ""

    # Normalize accented characters, e.g. "é" -> "e" (helps matching consistency)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")

    text = text.lower()
    text = _WHITESPACE_CHARS.sub(" ", text)
    text = _SEPARATOR_PUNCT.sub(" ", text)      # do this BEFORE stripping other chars
    text = _DISALLOWED_CHARS.sub(" ", text)
    text = _MULTI_SPACE.sub(" ", text)

    return text.strip()


if __name__ == "__main__":
    sample_text = """
    Shivam Raghuwanshi
    Python Developer
    Skills: Python, Machine Learning, SQL, FastAPI
    """
    cleaned = clean_text(sample_text)
    print("\n===== CLEANED TEXT =====\n")
    print(cleaned)

    # Quick sanity check for the comma-gluing edge case
    edge_case = "Skills: Python,SQL,Docker"
    print("\n===== EDGE CASE (no space after commas) =====\n")
    print(clean_text(edge_case))
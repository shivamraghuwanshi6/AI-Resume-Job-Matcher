from functools import lru_cache

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "all-MiniLM-L6-v2"
MAX_TOKENS = 256  # model's actual context limit — texts longer than this get truncated
CHUNK_OVERLAP_WORDS = 20  # rough word-based overlap between chunks to preserve context


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    """
    Load the sentence-transformer model once and cache it.
    Lazy-loaded (not at import time) so importing this module doesn't force
    a model download/load in contexts that never call the similarity function
    (e.g. unit tests for unrelated code).
    """
    return SentenceTransformer(MODEL_NAME)


def _chunk_text(text: str, max_words: int = 200, overlap: int = CHUNK_OVERLAP_WORDS) -> list[str]:
    """
    Split text into overlapping word-based chunks so long documents (resumes,
    job descriptions) aren't silently truncated by the model's token limit.

    max_words is a conservative word-count proxy for the model's 256-token
    limit (tokens != words, but this keeps chunks safely under the cap).
    """
    words = text.split()
    if len(words) <= max_words:
        return [text]

    chunks = []
    start = 0
    while start < len(words):
        end = start + max_words
        chunks.append(" ".join(words[start:end]))
        start = end - overlap  # step back slightly so chunks overlap
    return chunks


def _embed_long_text(text: str, model: SentenceTransformer):
    """
    Embed a document by chunking it and averaging chunk embeddings.
    For short texts (single chunk), this is equivalent to a direct embed.
    """
    chunks = _chunk_text(text)
    chunk_embeddings = model.encode(chunks, normalize_embeddings=True)
    return chunk_embeddings.mean(axis=0)


def calculate_semantic_similarity(resume_text: str, job_text: str) -> float:
    """
    Calculate semantic similarity between a resume and a job description
    using sentence embeddings, chunking long inputs to avoid truncation.

    Args:
        resume_text: Raw or cleaned resume text.
        job_text: Raw or cleaned job description text.

    Returns:
        Similarity score between 0 and 100.
    """
    if not resume_text.strip() or not job_text.strip():
        return 0.0

    model = _get_model()

    resume_embedding = _embed_long_text(resume_text, model)
    job_embedding = _embed_long_text(job_text, model)

    similarity = cosine_similarity([resume_embedding], [job_embedding])[0][0]
    score = max(0.0, min(100.0, similarity * 100))
    return round(float(score), 2)


if __name__ == "__main__":
    resume = """
    Computer Science student experienced in Python,
    machine learning and building predictive models.
    """
    job_description = """
    We are looking for a candidate experienced in
    developing machine learning models using Python.
    """
    score = calculate_semantic_similarity(resume, job_description)
    print("\n===== SEMANTIC MATCH =====\n")
    print(f"Semantic Similarity: {score}%")
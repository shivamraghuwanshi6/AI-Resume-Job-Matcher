import argparse
import logging
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """
    Extract all text from a PDF file, page by page.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Extracted text with pages separated by newlines.

    Raises:
        FileNotFoundError: If the PDF file doesn't exist.
        ValueError: If the PDF is invalid/corrupted or unreadable.
    """
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {pdf_path.suffix}")

    try:
        reader = PdfReader(pdf_path)
    except PdfReadError as e:
        raise ValueError(f"Could not read PDF (corrupted or invalid): {e}") from e

    if reader.is_encrypted:
        raise ValueError(f"PDF is encrypted and cannot be read: {pdf_path}")

    pages_text = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            page_text = page.extract_text()
        except Exception as e:
            logger.warning("Failed to extract text from page %d: %s", i, e)
            continue
        if page_text and page_text.strip():
            pages_text.append(page_text.strip())
        else:
            logger.warning("Page %d had no extractable text (possibly scanned/image-based)", i)

    full_text = "\n".join(pages_text)

    if not full_text.strip():
        logger.warning(
            "No text extracted from %s — file may be scanned/image-based and need OCR", pdf_path
        )

    return full_text


def main():
    parser = argparse.ArgumentParser(description="Extract text from a resume PDF.")
    parser.add_argument(
        "pdf_path",
        nargs="?",
        default="data/sample_resume.pdf",
        help="Path to the PDF file (default: data/sample_resume.pdf)",
    )
    args = parser.parse_args()

    try:
        text = extract_text_from_pdf(args.pdf_path)
    except (FileNotFoundError, ValueError) as e:
        logger.error(e)
        return

    print("\n===== EXTRACTED RESUME TEXT =====\n")
    print(text if text.strip() else "(no text extracted)")


if __name__ == "__main__":
    main()
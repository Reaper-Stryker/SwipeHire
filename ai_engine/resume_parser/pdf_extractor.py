"""Extract and normalize raw text from PDF resumes using PyMuPDF."""

import re
import unicodedata

try:
    import pymupdf
except ImportError:  # pragma: no cover - fallback for older PyMuPDF installs
    import fitz as pymupdf  # type: ignore[no-redef]


class PDFExtractionError(Exception):
    """Base error raised when text cannot be extracted from a PDF."""


class MalformedPDFError(PDFExtractionError):
    """Raised when a PDF is corrupted, encrypted, or unreadable."""


class EmptyPDFError(PDFExtractionError):
    """Raised when a PDF contains no usable text (e.g., blank or image-only)."""


def normalize_resume_text(raw_text: str) -> str:
    """Clean extracted PDF text while preserving meaningful line structure."""
    if not raw_text:
        return ""

    # Normalize Unicode compatibility characters (ligatures, smart quotes, etc.)
    text = unicodedata.normalize("NFKC", raw_text)
    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Remove null bytes and non-printable control chars (keep newline and tab)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)
    # Replace common PDF bullet glyphs with a clean dash
    text = re.sub(r"[\u2022\u2023\u25e6\u2043\u2219\uf0b7\u25aa\u25cf]+", "- ", text)

    cleaned_lines = []
    for line in text.split("\n"):
        # Collapse repeated horizontal whitespace within a line
        line = re.sub(r"[ \t\u00a0]+", " ", line).strip()
        cleaned_lines.append(line)

    # Collapse 3+ consecutive blank lines into a single blank line
    normalized = "\n".join(cleaned_lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized).strip()
    return normalized


def _extract_from_document(doc: "pymupdf.Document") -> str:
    if doc.needs_pass:
        raise MalformedPDFError(
            "This PDF is password-protected. Please upload an unlocked PDF resume."
        )

    if doc.page_count == 0:
        raise EmptyPDFError("The uploaded PDF contains no pages.")

    pages_text = []
    for page in doc:
        page_text = page.get_text("text") or ""
        if page_text.strip():
            pages_text.append(page_text)

    combined = normalize_resume_text("\n\n".join(pages_text))
    # Require at least a small amount of alphanumeric text to treat as usable
    alnum_chars = sum(1 for ch in combined if ch.isalnum())
    if not combined or alnum_chars < 10:
        raise EmptyPDFError(
            "No usable text could be extracted from this PDF. "
            "It may be empty or scanned/image-only."
        )

    return combined


def extract_text_from_pdf(file_path: str) -> str:
    """Extract normalized plain text from a PDF file on disk."""
    try:
        with pymupdf.open(file_path) as doc:
            return _extract_from_document(doc)
    except PDFExtractionError:
        raise
    except Exception as exc:
        raise MalformedPDFError(
            f"Unable to read the PDF file. It may be corrupted or invalid: {exc}"
        ) from exc


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """Extract normalized plain text from in-memory PDF bytes."""
    if not pdf_bytes:
        raise EmptyPDFError("The uploaded PDF file is empty.")

    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
            return _extract_from_document(doc)
    except PDFExtractionError:
        raise
    except Exception as exc:
        raise MalformedPDFError(
            f"Unable to read the PDF file. It may be corrupted or invalid: {exc}"
        ) from exc

# Resume Parser

Modular PDF text extraction and conservative rule-based resume parsing used by SwipeHire.

## Modules
- `pdf_extractor.py` — Extracts and normalizes text from PDF files using PyMuPDF (`pymupdf`). Detects corrupted, encrypted, blank, and image-only PDFs.
- `skill_extractor.py` — Detects canonical technical skills with word-boundary regex matching against a curated taxonomy.
- `resume_parser.py` — Orchestrates section splitting and structured extraction of skills, education (degree, institution, graduation year), work experience, internships, job titles, and conservative years-of-experience estimates.

## Notes
- Extracted fields are always marked `is_ai_extracted: True` so the API and UI clearly separate auto-extracted data from manually entered profile fields.
- Uncertain fields (e.g., years of experience without explicit statements or date ranges) return `null` with an explanatory note rather than guessing.

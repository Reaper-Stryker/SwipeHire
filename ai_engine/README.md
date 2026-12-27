# SwipeHire AI Engine

Independent AI/ML workspace for resume parsing, text preprocessing, and job-to-resume matching.

## Planned Tech Stack
- **PyMuPDF (`fitz`)** — PDF resume text extraction
- **spaCy** — NLP tokenization, entity & skill extraction
- **Scikit-learn** — TF-IDF vectorization & cosine similarity matching

## Directory Ownership

| Directory | Responsibility |
| --- | --- |
| `resume_parser/` | PDF text extraction (`pdf_extractor.py`) and skill extraction (`skill_extractor.py`) |
| `preprocessing/` | Text cleaning & normalization for resumes and job descriptions (`text_cleaner.py`) |
| `job_matcher/` | Resume-to-job matching (`matcher.py`) and compatibility scoring (`scoring.py`) |
| `models/` | Saved model artifacts or vectorizer configs (`.pkl`/`.joblib` ignored by Git) |
| `utils/` | Shared helpers (e.g., skill taxonomy loaders, logging) |
| `tests/` | Unit tests using small sample strings/fixtures (no personal resumes!) |

## Installation (AI/ML Developers)

> **Python version note:** Python 3.11 or 3.12 is recommended for prebuilt wheels of `spacy`, `PyMuPDF`, and `scikit-learn`.

```bash
cd ai_engine
python -m venv venv
.\venv\Scripts\Activate.ps1   # or source venv/bin/activate
pip install -r requirements.txt
```

Do **not** download large ML models or commit `.pkl`, `.joblib`, `.pt`, or PDF resume files to Git.

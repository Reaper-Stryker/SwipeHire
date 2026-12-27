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

## Integration Contract (No Microservice Required)

`ai_engine/interface.py` defines the pure-Python contract shared with the FastAPI backend (`backend/app/services/matching_service.py`):

- **Input:** `ResumeInput(user_id, resume_text, skills, preferred_roles, preferred_locations, experience_level)` and `List[JobCandidate]`
- **Output:** `List[MatchResult(job_id, match_score, matched_skills, missing_skills, explanation)]` with `match_score` normalized to `0.0–1.0`
- **Protocol:** Implement a class with `rank_jobs(self, candidate, jobs, limit=20) -> List[MatchResult]` and pass it into `MatchingService(engine=...)`.

The backend can import `ai_engine.interface` without installing `scikit-learn`, `spacy`, or `PyMuPDF`.

## Testing Independently

Run AI engine unit tests inside `ai_engine/` without needing PostgreSQL or FastAPI:

```powershell
# Windows PowerShell
cd ai_engine
.\venv\Scripts\Activate.ps1
pytest -v
```

```bash
# macOS / Linux
cd ai_engine
source venv/bin/activate
pytest -v
```

## Installation (AI/ML Developers)

> **Python version note:** Python 3.11 or 3.12 is recommended for prebuilt wheels of `spacy`, `PyMuPDF`, and `scikit-learn`.

```powershell
# Windows PowerShell
cd ai_engine
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
# macOS / Linux
cd ai_engine
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Do **not** download large ML models or commit `.pkl`, `.joblib`, `.pt`, or PDF resume files to Git.

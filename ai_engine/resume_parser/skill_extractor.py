"""Extract technical and domain skills from resume text using rule-based matching."""

import re
from typing import Dict, List

# Canonical skill name -> regex pattern (matched case-insensitively with safe boundaries)
SKILL_PATTERNS: Dict[str, str] = {
    # Programming Languages
    "Python": r"(?<![A-Za-z0-9])python(?![A-Za-z0-9])",
    "JavaScript": r"(?<![A-Za-z0-9])javascript(?![A-Za-z0-9])",
    "TypeScript": r"(?<![A-Za-z0-9])typescript(?![A-Za-z0-9])",
    "Java": r"(?<![A-Za-z0-9])java(?![A-Za-z0-9])",
    "C": r"(?<![A-Za-z0-9_+#])c(?![A-Za-z0-9_+#/])",
    "C++": r"(?<![A-Za-z0-9])c\+\+(?![A-Za-z0-9])",
    "C#": r"(?<![A-Za-z0-9])c#(?![A-Za-z0-9])",
    "Go": r"(?<![A-Za-z0-9])golang(?![A-Za-z0-9])",
    "Rust": r"(?<![A-Za-z0-9])rust(?![A-Za-z0-9])",
    "Ruby": r"(?<![A-Za-z0-9])ruby(?![A-Za-z0-9])",
    "PHP": r"(?<![A-Za-z0-9])php(?![A-Za-z0-9])",
    "Swift": r"(?<![A-Za-z0-9])swift(?![A-Za-z0-9])",
    "Kotlin": r"(?<![A-Za-z0-9])kotlin(?![A-Za-z0-9])",
    "SQL": r"(?<![A-Za-z0-9])sql(?![A-Za-z0-9])",
    "R": r"(?<![A-Za-z0-9])r programming(?![A-Za-z0-9])",
    "Scala": r"(?<![A-Za-z0-9])scala(?![A-Za-z0-9])",
    "Bash": r"(?<![A-Za-z0-9])(bash|shell scripting)(?![A-Za-z0-9])",
    "HTML": r"(?<![A-Za-z0-9])html5?(?![A-Za-z0-9])",
    "CSS": r"(?<![A-Za-z0-9])css3?(?![A-Za-z0-9])",
    # Frontend Frameworks & Libraries
    "React": r"(?<![A-Za-z0-9])react(?:\.js|js)?(?![A-Za-z0-9])",
    "Next.js": r"(?<![A-Za-z0-9])next\.?js(?![A-Za-z0-9])",
    "Vue.js": r"(?<![A-Za-z0-9])vue(?:\.js|js)?(?![A-Za-z0-9])",
    "Angular": r"(?<![A-Za-z0-9])angular(?![A-Za-z0-9])",
    "Redux": r"(?<![A-Za-z0-9])redux(?![A-Za-z0-9])",
    "Tailwind CSS": r"(?<![A-Za-z0-9])tailwind(?:\s*css)?(?![A-Za-z0-9])",
    "Bootstrap": r"(?<![A-Za-z0-9])bootstrap(?![A-Za-z0-9])",
    "Vite": r"(?<![A-Za-z0-9])vite(?![A-Za-z0-9])",
    # Backend Frameworks & APIs
    "FastAPI": r"(?<![A-Za-z0-9])fastapi(?![A-Za-z0-9])",
    "Django": r"(?<![A-Za-z0-9])django(?![A-Za-z0-9])",
    "Flask": r"(?<![A-Za-z0-9])flask(?![A-Za-z0-9])",
    "Node.js": r"(?<![A-Za-z0-9])node\.?js(?![A-Za-z0-9])",
    "Express.js": r"(?<![A-Za-z0-9])express(?:\.js|js)?(?![A-Za-z0-9])",
    "Spring Boot": r"(?<![A-Za-z0-9])spring\s*boot(?![A-Za-z0-9])",
    ".NET": r"(?<![A-Za-z0-9])(?:\.net|dotnet)(?![A-Za-z0-9])",
    "GraphQL": r"(?<![A-Za-z0-9])graphql(?![A-Za-z0-9])",
    "REST API": r"(?<![A-Za-z0-9])rest(?:ful)?\s*apis?(?![A-Za-z0-9])",
    "SQLAlchemy": r"(?<![A-Za-z0-9])sqlalchemy(?![A-Za-z0-9])",
    "Pydantic": r"(?<![A-Za-z0-9])pydantic(?![A-Za-z0-9])",
    "Alembic": r"(?<![A-Za-z0-9])alembic(?![A-Za-z0-9])",
    # Databases
    "PostgreSQL": r"(?<![A-Za-z0-9])(postgresql|postgres)(?![A-Za-z0-9])",
    "MySQL": r"(?<![A-Za-z0-9])mysql(?![A-Za-z0-9])",
    "SQLite": r"(?<![A-Za-z0-9])sqlite(?![A-Za-z0-9])",
    "MongoDB": r"(?<![A-Za-z0-9])mongodb(?![A-Za-z0-9])",
    "Redis": r"(?<![A-Za-z0-9])redis(?![A-Za-z0-9])",
    "Firebase": r"(?<![A-Za-z0-9])firebase(?![A-Za-z0-9])",
    "Supabase": r"(?<![A-Za-z0-9])supabase(?![A-Za-z0-9])",
    # AI / ML / Data
    "Machine Learning": r"(?<![A-Za-z0-9])machine learning(?![A-Za-z0-9])",
    "Deep Learning": r"(?<![A-Za-z0-9])deep learning(?![A-Za-z0-9])",
    "NLP": r"(?<![A-Za-z0-9])(nlp|natural language processing)(?![A-Za-z0-9])",
    "Scikit-learn": r"(?<![A-Za-z0-9])(scikit-learn|sklearn)(?![A-Za-z0-9])",
    "PyTorch": r"(?<![A-Za-z0-9])pytorch(?![A-Za-z0-9])",
    "TensorFlow": r"(?<![A-Za-z0-9])tensorflow(?![A-Za-z0-9])",
    "Keras": r"(?<![A-Za-z0-9])keras(?![A-Za-z0-9])",
    "Pandas": r"(?<![A-Za-z0-9])pandas(?![A-Za-z0-9])",
    "NumPy": r"(?<![A-Za-z0-9])numpy(?![A-Za-z0-9])",
    "spaCy": r"(?<![A-Za-z0-9])spacy(?![A-Za-z0-9])",
    "OpenCV": r"(?<![A-Za-z0-9])opencv(?![A-Za-z0-9])",
    "Data Analysis": r"(?<![A-Za-z0-9])data analysis(?![A-Za-z0-9])",
    "Power BI": r"(?<![A-Za-z0-9])power\s*bi(?![A-Za-z0-9])",
    "Tableau": r"(?<![A-Za-z0-9])tableau(?![A-Za-z0-9])",
    # Cloud / DevOps / Tooling
    "AWS": r"(?<![A-Za-z0-9])(aws|amazon web services)(?![A-Za-z0-9])",
    "Azure": r"(?<![A-Za-z0-9])azure(?![A-Za-z0-9])",
    "GCP": r"(?<![A-Za-z0-9])(gcp|google cloud)(?![A-Za-z0-9])",
    "Docker": r"(?<![A-Za-z0-9])docker(?![A-Za-z0-9])",
    "Kubernetes": r"(?<![A-Za-z0-9])(kubernetes|k8s)(?![A-Za-z0-9])",
    "Terraform": r"(?<![A-Za-z0-9])terraform(?![A-Za-z0-9])",
    "CI/CD": r"(?<![A-Za-z0-9])ci/cd(?![A-Za-z0-9])",
    "GitHub Actions": r"(?<![A-Za-z0-9])github actions(?![A-Za-z0-9])",
    "Git": r"(?<![A-Za-z0-9])git(?![A-Za-z0-9])",
    "Linux": r"(?<![A-Za-z0-9])linux(?![A-Za-z0-9])",
    "Nginx": r"(?<![A-Za-z0-9])nginx(?![A-Za-z0-9])",
    # Testing & Mobile
    "pytest": r"(?<![A-Za-z0-9])pytest(?![A-Za-z0-9])",
    "Jest": r"(?<![A-Za-z0-9])jest(?![A-Za-z0-9])",
    "Vitest": r"(?<![A-Za-z0-9])vitest(?![A-Za-z0-9])",
    "Selenium": r"(?<![A-Za-z0-9])selenium(?![A-Za-z0-9])",
    "Flutter": r"(?<![A-Za-z0-9])flutter(?![A-Za-z0-9])",
    "React Native": r"(?<![A-Za-z0-9])react native(?![A-Za-z0-9])",
    "Android": r"(?<![A-Za-z0-9])android(?![A-Za-z0-9])",
    "Figma": r"(?<![A-Za-z0-9])figma(?![A-Za-z0-9])",
}

_COMPILED_PATTERNS = {
    skill: re.compile(pattern, re.IGNORECASE)
    for skill, pattern in SKILL_PATTERNS.items()
}


def extract_skills(text: str) -> List[str]:
    """Extract normalized canonical skills from resume text.

    Uses conservative word-boundary regex matching against a curated taxonomy.
    """
    if not text or not text.strip():
        return []

    found = [
        skill
        for skill, pattern in _COMPILED_PATTERNS.items()
        if pattern.search(text)
    ]
    return sorted(found, key=str.lower)

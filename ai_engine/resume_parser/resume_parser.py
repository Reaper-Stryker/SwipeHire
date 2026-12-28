"""Modular rule-based resume information extraction pipeline.

Extracts structured fields from normalized resume text conservatively and marks
the output clearly as auto-extracted so downstream UI/API layers can distinguish
it from manually entered profile data.
"""

from datetime import datetime
import re
from typing import Dict, List, Optional

from ai_engine.resume_parser.pdf_extractor import extract_text_from_pdf
from ai_engine.resume_parser.skill_extractor import extract_skills

_DEGREE_RE = re.compile(
    r"\b("
    r"Ph\.?\s*D\.?|Doctor(?:ate)?|"
    r"M\.?\s*Tech\.?|M\.?\s*S\.?|M\.?\s*Sc\.?|M\.?\s*C\.?\s*A\.?|MBA|Master(?:'s|s)?(?:\s+of\s+[A-Za-z ]{2,30})?|"
    r"B\.?\s*Tech\.?|B\.?\s*E\.?|B\.?\s*S\.?|B\.?\s*Sc\.?|B\.?\s*C\.?\s*A\.?|Bachelor(?:'s|s)?(?:\s+of\s+[A-Za-z ]{2,30})?|"
    r"Associate(?:'s)?(?:\s+Degree)?|Diploma"
    r")\b",
    re.IGNORECASE,
)

_INSTITUTION_RE = re.compile(
    r"\b([A-Z][A-Za-z0-9&.,' -]{2,60}?"
    r"(?:University|Institute of Technology|Institute|College|School of Engineering|Polytechnic|Academy))\b"
)

_YEAR_RE = re.compile(r"\b(19[89]\d|20[0-3]\d)\b")

_DATE_RANGE_RE = re.compile(
    r"\b(19[89]\d|20[0-2]\d)\s*(?:-|–|—|to)\s*(present|current|19[89]\d|20[0-3]\d)\b",
    re.IGNORECASE,
)

_EXPLICIT_YEARS_RE = re.compile(
    r"\b(\d{1,2}(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:professional\s+|work\s+|software\s+|industry\s+)?experience\b",
    re.IGNORECASE,
)

_TITLE_KEYWORDS = (
    r"Software Engineer|Software Developer|Full[\s-]?Stack Developer|Full[\s-]?Stack Engineer|"
    r"Backend Developer|Backend Engineer|Frontend Developer|Frontend Engineer|"
    r"Web Developer|Mobile Developer|Data Scientist|Data Analyst|Data Engineer|"
    r"Machine Learning Engineer|ML Engineer|AI Engineer|DevOps Engineer|"
    r"Cloud Engineer|QA Engineer|Test Engineer|Product Manager|UI/UX Designer|"
    r"Research Assistant|Teaching Assistant|Systems Engineer|Security Analyst|"
    r"Database Administrator|Site Reliability Engineer|SRE|Analyst|Developer|Engineer"
)

_INTERN_TITLE_RE = re.compile(
    rf"\b((?:{_TITLE_KEYWORDS})(?:\s+Intern)?|Intern(?:ship)?(?:\s*[-–:]\s*[A-Za-z ]{{2,30}})?)\b",
    re.IGNORECASE,
)

_ROLE_LINE_RE = re.compile(
    rf"\b((?:Senior|Junior|Lead|Associate|Principal|Staff)?\s*(?:{_TITLE_KEYWORDS})(?:\s+Intern)?|"
    r"[A-Za-z]+(?:\s+[A-Za-z]+){0,2}\s+Intern)\b",
    re.IGNORECASE,
)

_SECTION_HEADERS = {
    "education": re.compile(r"^(?:education|academic background|academics|qualifications)\s*:?$", re.I),
    "experience": re.compile(
        r"^(?:experience|work experience|employment|professional experience|career history)\s*:?$",
        re.I,
    ),
    "internships": re.compile(r"^(?:internships?|industrial training|internship experience)\s*:?$", re.I),
    "skills": re.compile(r"^(?:skills|technical skills|core competencies|technologies)\s*:?$", re.I),
    "projects": re.compile(r"^(?:projects|academic projects|personal projects)\s*:?$", re.I),
    "summary": re.compile(r"^(?:summary|objective|profile|about)\s*:?$", re.I),
    "certifications": re.compile(r"^(?:certifications?|licenses?|awards|achievements)\s*:?$", re.I),
}


def _split_sections(text: str) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {"_header": []}
    current = "_header"

    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if not line:
            continue

        matched_section = None
        if len(line) <= 45:
            for name, pattern in _SECTION_HEADERS.items():
                if pattern.match(line):
                    matched_section = name
                    break

        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)

    return sections


def _extract_education(lines: List[str]) -> List[Dict[str, Optional[str]]]:
    entries: List[Dict[str, Optional[str]]] = []
    if not lines:
        return entries

    # Scan line by line with small context window for degree + institution + year
    i = 0
    while i < len(lines):
        line = lines[i]
        deg_match = _DEGREE_RE.search(line)
        inst_match = _INSTITUTION_RE.search(line)
        if deg_match or inst_match:
            context = " | ".join(lines[i : min(i + 2, len(lines))])
            degree = deg_match.group(0).strip() if deg_match else None
            if not degree:
                ctx_deg = _DEGREE_RE.search(context)
                degree = ctx_deg.group(0).strip() if ctx_deg else None

            institution = inst_match.group(1).strip(" ,;-") if inst_match else None
            if not institution:
                ctx_inst = _INSTITUTION_RE.search(context)
                institution = ctx_inst.group(1).strip(" ,;-") if ctx_inst else None

            years = _YEAR_RE.findall(context)
            graduation_year = years[-1] if years else None

            entry = {
                "degree": degree,
                "institution": institution,
                "graduation_year": graduation_year,
            }
            if entry not in entries:
                entries.append(entry)
            if not deg_match and inst_match and i + 1 < len(lines) and _DEGREE_RE.search(lines[i + 1]):
                i += 1
        i += 1

    return entries


def _extract_roles(lines: List[str], *, internships_only: bool = False) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    seen = set()

    for line in lines:
        cleaned = line.lstrip("- ").strip()
        if not cleaned or len(cleaned) < 4:
            continue
        is_intern = bool(re.search(r"\bintern(?:ship)?\b", cleaned, re.IGNORECASE))
        if internships_only and not is_intern:
            # In a dedicated internships section, still capture role lines
            match = _ROLE_LINE_RE.search(cleaned)
        elif not internships_only and is_intern:
            continue
        else:
            match = _ROLE_LINE_RE.search(cleaned)

        if match:
            title = re.sub(r"\s+", " ", match.group(1)).strip(" ,;-|")
            key = (title.lower(), cleaned[:80].lower())
            if key not in seen:
                seen.add(key)
                items.append(
                    {
                        "title": title,
                        "snippet": cleaned[:180],
                    }
                )
    return items


def _estimate_years_of_experience(
    full_text: str, experience_lines: List[str]
) -> Dict[str, Optional[object]]:
    explicit = _EXPLICIT_YEARS_RE.search(full_text)
    if explicit:
        return {
            "years": float(explicit.group(1)),
            "method": "explicit_mention",
            "note": "Extracted from an explicit statement in the resume.",
        }

    current_year = datetime.now().year
    ranges = []
    for line in experience_lines:
        for start_s, end_s in _DATE_RANGE_RE.findall(line):
            start_y = int(start_s)
            end_y = current_year if end_s.lower() in {"present", "current"} else int(end_s)
            if 1980 <= start_y <= end_y <= current_year + 1:
                ranges.append((start_y, end_y))

    if ranges:
        # Merge overlapping year spans to avoid double-counting
        ranges.sort()
        merged = [list(ranges[0])]
        for s, e in ranges[1:]:
            if s <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], e)
            else:
                merged.append([s, e])
        total = sum(e - s for s, e in merged)
        return {
            "years": float(total),
            "method": "estimated_from_dates",
            "note": "Approximate estimate from year ranges in the experience section; please verify.",
        }

    return {
        "years": None,
        "method": "not_detected",
        "note": "Could not confidently determine years of experience.",
    }


def parse_resume_text(text: str) -> Dict:
    """Parse normalized resume text into structured, rule-based JSON data."""
    sections = _split_sections(text)
    skills = extract_skills(text)

    education_lines = sections.get("education", [])
    education = _extract_education(education_lines)
    if not education:
        # Conservative fallback: only match lines containing explicit degree keywords
        degree_lines = [ln for ln in text.split("\n") if _DEGREE_RE.search(ln)]
        education = _extract_education(degree_lines)

    experience_lines = sections.get("experience", [])
    internship_section_lines = sections.get("internships", [])

    work_experience = _extract_roles(experience_lines, internships_only=False)

    # Combine internships from dedicated section and internship lines in experience section
    intern_source = internship_section_lines + [
        ln for ln in experience_lines if re.search(r"\bintern(?:ship)?\b", ln, re.IGNORECASE)
    ]
    internships = _extract_roles(intern_source, internships_only=True)

    titles_seen = set()
    job_titles: List[str] = []
    for item in work_experience + internships:
        t = item["title"]
        if t.lower() not in titles_seen:
            titles_seen.add(t.lower())
            job_titles.append(t)

    years_info = _estimate_years_of_experience(text, experience_lines)

    return {
        "is_ai_extracted": False,
        "extraction_method": "rule_based",
        "parser_engine": "pymupdf_rule_based",
        "skills": skills,
        "education": education,
        "work_experience": work_experience,
        "internships": internships,
        "job_titles": job_titles,
        "years_of_experience": years_info["years"],
        "years_of_experience_method": years_info["method"],
        "years_of_experience_note": years_info["note"],
    }


def parse_resume_pdf(file_path: str) -> Dict:
    """Extract text from a PDF file and return both raw text and parsed data."""
    extracted_text = extract_text_from_pdf(file_path)
    parsed = parse_resume_text(extracted_text)
    return {
        "extracted_text": extracted_text,
        "parsed_data": parsed,
    }

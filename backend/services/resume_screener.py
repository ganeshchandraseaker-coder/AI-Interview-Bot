import re
from typing import Any
import fitz  # PyMuPDF

from domains import DOMAIN_MAP

EDUCATION_KEYWORDS = [
    "b.sc", "bsc", "b.e", "b.tech", "btech", "bca", "mca", "m.sc", "msc",
    "m.tech", "mtech", "bachelor", "master", "degree", "university", "college",
    "computer science", "information technology", "data science", "software engineering",
    "electronics", "mathematics", "cgpa", "gpa", "percentage", "education", "academic"
]

PROJECT_SECTION_KEYWORDS = [
    "projects", "project", "academic project", "capstone", "mini project",
    "major project", "experience", "internship", "built", "developed",
    "designed", "implemented", "deployed", "created", "architected", "github"
]

CERT_AND_EXTRA_KEYWORDS = [
    "certification", "certified", "certificate", "hackathon", "workshop",
    "internship", "achievement", "award", "github", "portfolio", "leetcode", "hackerrank"
]


def extract_text_from_pdf(pdf_bytes: bytes) -> tuple[str, int]:
    """Extract plain text and page count from an uploaded PDF using PyMuPDF."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages_text: list[str] = []
    try:
        page_count = len(doc)
        for page in doc:
            pages_text.append(page.get_text("text"))
    finally:
        doc.close()
    full_text = "\n".join(pages_text).strip()
    return full_text, page_count


def _match_keywords(normalized_text: str, keywords: list[str]) -> list[str]:
    found: list[str] = []
    for kw in keywords:
        # Word-boundary aware matching while allowing symbols like c++, node.js, b.sc
        escaped = re.escape(kw)
        pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
        if re.search(pattern, normalized_text):
            found.append(kw)
    return found


def analyze_resume(resume_text: str, domain_id: str, page_count: int = 1) -> dict[str, Any]:
    """
    Analyze extracted resume text against a target placement domain.
    Scoring breakdown (100 points total):
      - Domain Skills & Technical Relevance: 50 pts
      - Projects & Practical Application: 25 pts
      - Education & Academic Background: 15 pts
      - Resume Structure & Completeness: 10 pts
    Eligibility threshold: 80/100.
    """
    domain = DOMAIN_MAP[domain_id]
    normalized = re.sub(r"\s+", " ", resume_text.lower()).strip()
    words = re.findall(r"[a-zA-Z0-9\+\.#]+", resume_text)
    word_count = len(words)

    core_found = _match_keywords(normalized, domain["core_skills"])
    secondary_found = _match_keywords(normalized, domain["secondary_skills"])

    # 1. Domain Skills & Technical Relevance (0 - 50 pts)
    # Reaching ~7 core skills + ~4 secondary skills gives full marks for skills.
    core_ratio = min(len(core_found) / 7.0, 1.0)
    secondary_ratio = min(len(secondary_found) / 4.0, 1.0)
    skills_score = round(core_ratio * 38.0 + secondary_ratio * 12.0, 1)

    # 2. Projects & Practical Application (0 - 25 pts)
    project_hits = _match_keywords(normalized, PROJECT_SECTION_KEYWORDS)
    cert_hits = _match_keywords(normalized, CERT_AND_EXTRA_KEYWORDS)
    has_project_section = any(k in normalized for k in ["projects", "project", "academic project", "capstone"])
    action_verbs = [
        v for v in ["built", "developed", "designed", "implemented", "deployed", "created", "automated", "tested", "trained", "analyzed"]
        if re.search(rf"\b{v}\b", normalized)
    ]
    project_score = 0.0
    if has_project_section:
        project_score += 9.0
    project_score += min(len(action_verbs) / 4.0, 1.0) * 10.0
    project_score += min(len(cert_hits) / 3.0, 1.0) * 6.0
    project_score = round(min(project_score, 25.0), 1)

    # 3. Education & Academic Background (0 - 15 pts)
    edu_hits = _match_keywords(normalized, EDUCATION_KEYWORDS)
    education_score = round(min(len(edu_hits) / 4.0, 1.0) * 15.0, 1)

    # 4. Structure & Completeness (0 - 10 pts)
    structure_score = 0.0
    if word_count >= 120:
        structure_score += 5.0
    elif word_count >= 60:
        structure_score += 2.5
    section_markers = sum(
        1 for sec in ["skills", "education", "project", "summary", "objective", "experience", "certification"]
        if sec in normalized
    )
    structure_score += min(section_markers / 4.0, 1.0) * 5.0
    structure_score = round(min(structure_score, 10.0), 1)

    total_score = round(min(skills_score + project_score + education_score + structure_score, 100.0), 1)
    eligible = total_score >= 80.0

    missing_core = [s for s in domain["core_skills"] if s not in core_found][:6]
    missing_secondary = [s for s in domain["secondary_skills"] if s not in secondary_found][:4]

    suggestions: list[str] = []
    if len(core_found) < 7:
        suggestions.append(
            f"Strengthen your core {domain_id} skill coverage. Consider adding verified experience with: {', '.join(missing_core[:5])}."
        )
    if len(secondary_found) < 3 and missing_secondary:
        suggestions.append(
            f"Include supporting ecosystem tools for {domain_id} such as {', '.join(missing_secondary[:3])}."
        )
    if not has_project_section or len(action_verbs) < 3:
        suggestions.append(
            "Add a dedicated Projects section detailing 2-3 academic or personal projects with action verbs (Built, Implemented, Deployed) and measurable outcomes."
        )
    if len(edu_hits) < 3:
        suggestions.append(
            "Clearly state your degree (e.g., B.Sc / BCA / B.Tech / MCA), specialization, institution, and CGPA/percentage under an Education section."
        )
    if len(cert_hits) < 2:
        suggestions.append(
            "Mention relevant internships, certifications, workshops, or GitHub/coding profile links to demonstrate hands-on readiness."
        )
    if word_count < 120:
        suggestions.append(
            "Your resume text is quite brief. Expand project descriptions, technical stack details, and coursework."
        )
    if eligible and not suggestions:
        suggestions.append(
            f"Strong alignment with {domain_id}. Your resume covers core skills, project impact, and academic qualifications well."
        )

    preview_lines = [line.strip() for line in resume_text.splitlines() if line.strip()][:6]

    return {
        "score": total_score,
        "eligible": eligible,
        "threshold": 80,
        "domain": domain_id,
        "page_count": page_count,
        "word_count": word_count,
        "breakdown": {
            "skills_relevance": {"score": skills_score, "max": 50},
            "projects_experience": {"score": project_score, "max": 25},
            "education": {"score": education_score, "max": 15},
            "structure_clarity": {"score": structure_score, "max": 10},
        },
        "skills_found": core_found + secondary_found,
        "core_skills_found": core_found,
        "secondary_skills_found": secondary_found,
        "missing_recommended_skills": missing_core,
        "education_detected": edu_hits[:8],
        "projects_signals": list(dict.fromkeys(project_hits + action_verbs + cert_hits))[:10],
        "improvement_suggestions": suggestions,
        "extracted_preview": "\n".join(preview_lines),
    }

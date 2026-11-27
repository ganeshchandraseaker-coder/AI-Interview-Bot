import re
from typing import Any

import fitz

from domains import DOMAIN_MAP

EDUCATION_KEYWORDS = [
    "b.sc", "bsc", "b.e", "b.tech", "btech", "bca", "mca", "m.sc", "msc",
    "m.tech", "mtech", "bachelor", "master", "degree", "university", "college",
    "computer science", "information technology", "data science", "software engineering",
    "electronics", "mathematics", "cgpa", "gpa", "percentage",
]

PROJECT_SECTION_KEYWORDS = [
    "projects", "project", "academic project", "capstone", "mini project",
    "major project",
]

EXPERIENCE_KEYWORDS = [
    "internship", "intern", "experience", "professional experience",
    "work experience", "employment", "work history", "freelance",
]

CERTIFICATION_KEYWORDS = [
    "certification", "certified", "certificate", "hackathon", "workshop",
]

ACTION_VERBS = [
    "built", "developed", "designed", "implemented", "deployed", "created",
    "architected", "automated", "tested", "trained", "analyzed",
]

PROJECT_IDEAS = {
    "Python Developer": "Build a documented REST API with authentication, database persistence, automated tests, and deployment.",
    "Java Developer": "Build a Spring Boot service with REST endpoints, database persistence, validation, and JUnit tests.",
    "Full Stack Developer": "Build and deploy a full-stack application with a responsive React interface, API, and persistent database.",
    "Web Developer": "Build an accessible, responsive website and document its UI decisions, browser testing, and performance.",
    "Data Science": "Complete an end-to-end analysis project with data cleaning, exploratory analysis, visualizations, and explained findings.",
    "Artificial Intelligence & Machine Learning": "Train and evaluate a model on a documented dataset, compare it with a baseline, and expose it through a small demo.",
    "Software Testing": "Create a test plan and automate UI and API tests for a sample application, including reproducible bug reports.",
}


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
    for keyword in keywords:
        escaped = re.escape(keyword)
        pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
        if re.search(pattern, normalized_text):
            found.append(keyword)
    return found


def _evidence_lines(resume_text: str, keywords: list[str], limit: int = 4) -> list[str]:
    lines = []
    for line in resume_text.splitlines():
        candidate = line.strip()
        if candidate and _match_keywords(candidate.lower(), keywords):
            lines.append(candidate[:200])
            if len(lines) == limit:
                break
    return lines


def analyze_resume(resume_text: str, domain_id: str, page_count: int = 1) -> dict[str, Any]:
    """Score and summarize evidence extracted from a resume against a placement domain."""
    domain = DOMAIN_MAP[domain_id]
    normalized = re.sub(r"\s+", " ", resume_text.lower()).strip()
    words = re.findall(r"[a-zA-Z0-9\+\.#]+", resume_text)
    word_count = len(words)

    core_found = _match_keywords(normalized, domain["core_skills"])
    secondary_found = _match_keywords(normalized, domain["secondary_skills"])
    action_verbs = _match_keywords(normalized, ACTION_VERBS)
    project_hits = _match_keywords(normalized, PROJECT_SECTION_KEYWORDS)
    experience_hits = _match_keywords(normalized, EXPERIENCE_KEYWORDS)
    certification_hits = _match_keywords(normalized, CERTIFICATION_KEYWORDS)
    education_hits = _match_keywords(normalized, EDUCATION_KEYWORDS)

    has_project_section = bool(project_hits)
    section_markers = sum(
        1 for section in [
            "skills", "education", "project", "summary", "objective",
            "experience", "certification",
        ]
        if section in normalized
    )

    technical_score = round(
        min(len(core_found) / 7.0, 1.0) * 20.0
        + min(len(secondary_found) / 4.0, 1.0) * 10.0,
        1,
    )
    domain_knowledge_score = round(min(len(core_found) / 7.0, 1.0) * 10.0, 1)

    project_score = (
        (7.0 if has_project_section else 0.0)
        + (min(len(action_verbs) / 4.0, 1.0) * 8.0 if has_project_section else 0.0)
        + (min(len(core_found) / 4.0, 1.0) * 5.0 if has_project_section else 0.0)
    )
    project_score = round(min(project_score, 20.0), 1)

    experience_score = round(min(len(experience_hits) / 2.0, 1.0) * 15.0, 1)
    education_score = round(min(len(education_hits) / 4.0, 1.0) * 10.0, 1)
    certification_score = round(min(len(certification_hits) / 2.0, 1.0) * 5.0, 1)

    structure_score = 0.0
    if word_count >= 120:
        structure_score += 5.0
    elif word_count >= 60:
        structure_score += 2.5
    structure_score += min(section_markers / 4.0, 1.0) * 5.0
    structure_score = round(min(structure_score, 10.0), 1)

    breakdown = {
        "technical_skills": {"label": "Technical Skills", "score": technical_score, "max": 30},
        "domain_knowledge": {"label": "Domain Knowledge", "score": domain_knowledge_score, "max": 15},
        "projects": {"label": "Projects", "score": project_score, "max": 20},
        "experience": {"label": "Internship & Experience", "score": experience_score, "max": 10},
        "education": {"label": "Education", "score": education_score, "max": 10},
        "certifications": {"label": "Certifications", "score": certification_score, "max": 5},
        "structure": {"label": "Resume Structure", "score": structure_score, "max": 10},
    }
    total_score = round(sum(item["score"] for item in breakdown.values()), 1)

    missing_core = [skill for skill in domain["core_skills"] if skill not in core_found]
    missing_secondary = [skill for skill in domain["secondary_skills"] if skill not in secondary_found]
    missing_skills = (missing_core + missing_secondary)[:8]

    strong_points: list[str] = []
    if core_found or secondary_found:
        strong_points.append(f"Domain-related technical skills found: {', '.join(core_found + secondary_found[:4])}.")
    if has_project_section:
        strong_points.append("A project section is present in the extracted resume.")
    if action_verbs:
        strong_points.append(f"Practical contribution verbs found: {', '.join(action_verbs[:5])}.")
    if education_hits:
        strong_points.append(f"Education details found: {', '.join(education_hits[:5])}.")
    if experience_hits:
        strong_points.append(f"Internship or work experience references found: {', '.join(experience_hits)}.")
    if certification_hits:
        strong_points.append(f"Certification or professional development references found: {', '.join(certification_hits)}.")
    if not strong_points:
        strong_points.append("The uploaded PDF contains readable resume text for this domain screening.")

    weak_points: list[str] = []
    if not core_found:
        weak_points.append(f"No listed core {domain_id} skills were found in the extracted text.")
    elif len(core_found) < 4:
        weak_points.append("Add more domain-specific skills and support each with evidence from coursework or hands-on work.")
    if not has_project_section or not action_verbs:
        weak_points.append("Project work or specific personal contributions are not clearly evidenced.")
    if not experience_hits:
        weak_points.append("No internship or work experience section was detected.")
    if not education_hits:
        weak_points.append("No education qualification details were detected.")
    if not certification_hits:
        weak_points.append("No certification or professional development references were detected.")

    suggestions: list[str] = []
    if missing_skills:
        suggestions.append(
            f"Build and demonstrate relevant {domain_id} skills; currently absent keywords include: {', '.join(missing_skills[:5])}."
        )
    if core_found and len(core_found) < 7:
        suggestions.append(
            f"Add a concrete project or coursework example showing how you used {', '.join(core_found[:4])}, including your contribution and outcome."
        )
    if not has_project_section:
        suggestions.append("Add a dedicated Projects section with project purpose, your role, technologies, and measurable outcomes.")
    elif not action_verbs:
        suggestions.append("Describe your project contributions with specific action verbs and verifiable results.")
    if not experience_hits:
        suggestions.append("If applicable, include internships, employment, freelance work, or relevant volunteer experience with dates and responsibilities.")
    if not education_hits:
        suggestions.append("Add your degree, specialization, institution, and graduation date; include CGPA or percentage if you want to highlight it.")
    if not certification_hits:
        suggestions.append(f"Consider a relevant {domain_id} course or certification, and list it only after completion.")
    if word_count < 120:
        suggestions.append("The extracted resume is brief; add concise, evidence-based details for skills, education, and projects.")
    if section_markers < 4:
        suggestions.append("Use clear, consistently named sections such as Summary, Skills, Education, Projects, and Experience.")
    suggestions.append("Use concise bullet points with consistent dates and quantify outcomes where the figures can be verified.")

    skills_to_improve = [
        f"Add a practical example and proficiency context for {skill}."
        for skill in core_found[:3]
    ]
    if not skills_to_improve and missing_core:
        skills_to_improve = [f"Develop and demonstrate {skill} through coursework or a small project." for skill in missing_core[:3]]

    suggested_technologies = (missing_core + missing_secondary)[:6]
    if not suggested_technologies:
        suggested_technologies = secondary_found[:4]

    project_recommendation = PROJECT_IDEAS[domain_id]
    if missing_skills:
        project_recommendation += f" Prioritize these currently missing skills: {', '.join(missing_skills[:3])}."

    return {
        "score": total_score,
        "domain": domain_id,
        "page_count": page_count,
        "word_count": word_count,
        "breakdown": breakdown,
        "skills_found": core_found + secondary_found,
        "core_skills_found": core_found,
        "secondary_skills_found": secondary_found,
        "missing_recommended_skills": missing_skills[:6],
        "missing_skills": missing_skills,
        "skills_to_improve": skills_to_improve,
        "education_detected": education_hits,
        "experience_detected": experience_hits,
        "certifications_detected": certification_hits,
        "projects_signals": list(dict.fromkeys(project_hits + action_verbs)),
        "strong_points": strong_points,
        "weak_points": weak_points,
        "improvement_suggestions": suggestions,
        "suggested_technologies_to_learn": suggested_technologies,
        "resume_formatting_improvements": [
            item for item, applies in [
                ("Add clear section headings so education, projects, and skills are easy to locate.", section_markers < 4),
                ("Expand very brief sections with concise, relevant details.", word_count < 120),
                ("Use consistent date formats and concise bullet points with measurable outcomes.", True),
            ] if applies
        ],
        "domain_learning_recommendations": [
            f"Prioritize learning and practicing {', '.join(suggested_technologies[:4])} for {domain_id}."
            if suggested_technologies
            else f"Deepen your {domain_id} knowledge through an end-to-end project and document the design choices and results."
        ],
        "project_experience_assessment": (
            "A project section and contribution evidence were detected."
            if has_project_section and action_verbs
            else "Project experience is not clearly supported by both a project section and contribution details."
        ),
        "recommended_projects": [project_recommendation],
        "project_evidence": _evidence_lines(resume_text, PROJECT_SECTION_KEYWORDS + ACTION_VERBS),
        "experience_evidence": _evidence_lines(resume_text, EXPERIENCE_KEYWORDS),
        "extracted_preview": "\n".join([line.strip() for line in resume_text.splitlines() if line.strip()][:6]),
    }

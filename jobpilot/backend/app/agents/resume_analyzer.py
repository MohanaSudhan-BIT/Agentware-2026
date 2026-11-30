import re
from pathlib import Path
from typing import Any

from app.agents.base import extract_skills


def extract_text(path: Path, mime: str) -> str:
    if mime == "application/pdf" or path.suffix.lower() == ".pdf":
        import fitz

        doc = fitz.open(path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text
    if path.suffix.lower() == ".docx":
        import docx

        document = docx.Document(path)
        return "\n".join(p.text for p in document.paragraphs)
    raise ValueError("Unsupported resume format")


def build_profile(text: str, sample: dict[str, Any]) -> dict[str, Any]:
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone_match = re.search(r"\+?\d[\d\s().-]{7,}\d", text)
    name = sample.get("full_name", "")
    if not name:
        first_line = next((line.strip() for line in text.splitlines() if line.strip()), "")
        name = first_line[:80]
    skills = extract_skills(text)
    if not skills:
        skills = sample.get("skills", [])
    education = sample.get("education", [])
    projects = sample.get("projects", [])
    certifications = sample.get("certifications", [])
    missing = []
    if not email_match:
        missing.append("email")
    if not phone_match:
        missing.append("phone")
    if not education:
        missing.append("education")
    if not skills:
        missing.append("skills")
    return {
        "full_name": name or sample.get("full_name", "Candidate"),
        "email": email_match.group(0) if email_match else sample.get("email", ""),
        "phone": phone_match.group(0) if phone_match else sample.get("phone", ""),
        "location": sample.get("location", ""),
        "summary": sample.get("summary", text[:500]),
        "experience_years": sample.get("experience_years", 0),
        "education": education,
        "projects": projects,
        "certifications": certifications,
        "skills": skills,
        "missing_fields": missing,
    }
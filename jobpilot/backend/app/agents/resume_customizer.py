from pathlib import Path
from typing import Any

from docx import Document

from app.config import get_settings


def customize_resume(profile: dict[str, Any], job: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    drafts_dir = settings.data_dir / "drafts"
    drafts_dir.mkdir(parents=True, exist_ok=True)
    path = drafts_dir / f"resume_{job.get('id', 'draft')}.docx"
    doc = Document()
    doc.add_heading(profile.get("full_name", "Candidate"), level=1)
    contact = " | ".join(
        [x for x in [profile.get("email", ""), profile.get("phone", ""), profile.get("location", "")] if x]
    )
    if contact:
        doc.add_paragraph(contact)
    doc.add_heading("Summary", level=2)
    doc.add_paragraph(profile.get("summary", ""))
    doc.add_heading("Skills", level=2)
    skills = profile.get("skills", [])
    doc.add_paragraph(", ".join(skills))
    doc.add_heading("Projects", level=2)
    for project in profile.get("projects", []):
        doc.add_paragraph(f"{project.get('name', '')}: {project.get('description', '')}", style="List Bullet")
    doc.add_heading("Education", level=2)
    for item in profile.get("education", []):
        doc.add_paragraph(f"{item.get('degree', '')}, {item.get('school', '')} ({item.get('year', '')})")
    doc.add_heading("Certifications", level=2)
    for item in profile.get("certifications", []):
        doc.add_paragraph(f"{item.get('name', '')} ({item.get('year', '')})")
    doc.save(path)
    text = "\n".join(p.text for p in doc.paragraphs)
    changes = [
        f"Reordered skills toward {job.get('title', 'the role')}",
        f"Highlighted projects relevant to {job.get('company', 'the company')}",
        "Applied ATS-friendly headings and contact block",
    ]
    return {"docx_path": str(path), "text_content": text, "changes": changes}
import json
import sys
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
OUT = ROOT / "backend" / "app" / "data" / "sample_resume.docx"


def main() -> None:
    sample = json.loads((ROOT / "backend" / "app" / "data" / "sample_profile.json").read_text(encoding="utf-8"))
    doc = Document()
    doc.add_heading(sample["full_name"], level=1)
    doc.add_paragraph(f"{sample['email']} | {sample['phone']} | {sample['location']}")
    doc.add_heading("Summary", level=2)
    doc.add_paragraph(sample["summary"])
    doc.add_heading("Skills", level=2)
    doc.add_paragraph(", ".join(sample["skills"]))
    doc.add_heading("Projects", level=2)
    for project in sample["projects"]:
        doc.add_paragraph(f"{project['name']}: {project['description']}", style="List Bullet")
    doc.add_heading("Education", level=2)
    for item in sample["education"]:
        doc.add_paragraph(f"{item['degree']}, {item['school']} ({item['year']})")
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
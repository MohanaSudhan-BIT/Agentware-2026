from pathlib import Path

from docx import Document

from app.agents.resume_analyzer import build_profile, extract_text


def test_docx_extraction(tmp_path: Path):
    path = tmp_path / "resume.docx"
    doc = Document()
    doc.add_paragraph("Alex Candidate")
    doc.add_paragraph("alex@example.com")
    doc.add_paragraph("Python FastAPI React PostgreSQL Docker AWS")
    doc.save(path)
    text = extract_text(path, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    assert "Python" in text
    profile = build_profile(text, {"full_name": "Alex Candidate", "skills": [], "education": [], "projects": [], "certifications": []})
    assert profile["email"] == "alex@example.com"
    assert "Python" in profile["skills"]


def test_invalid_file_rejected(tmp_path: Path):
    path = tmp_path / "resume.txt"
    path.write_text("not a resume", encoding="utf-8")
    try:
        extract_text(path, "text/plain")
    except ValueError as exc:
        assert "Unsupported" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_upload_resume(client):
    path = Path("backend/app/data/sample_resume.docx")
    if not path.exists():
        from scripts.make_sample_resume import main as make_sample

        make_sample()
    with path.open("rb") as handle:
        response = client.post(
            "/api/resume/upload",
            files={"file": ("sample.docx", handle, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
    assert response.status_code == 200
    assert "Python" in response.json()["extracted_text"]
    assert client.get("/api/resume").status_code == 200
    assert client.delete("/api/resume").status_code == 200
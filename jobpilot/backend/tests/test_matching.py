from app.agents.matcher import score_job


def test_match_score_components():
    job = {
        "title": "AI Engineer",
        "description": "Python LangGraph FastAPI React",
        "requirements": ["Python", "LangGraph", "FastAPI"],
        "preferred_skills": ["React"],
        "location": "Remote",
        "work_arrangement": "remote",
    }
    profile = {
        "skills": ["Python", "FastAPI", "React", "LangGraph"],
        "education": [{"degree": "BS CS"}],
        "projects": [{"skills": ["Python", "FastAPI"]}],
        "experience_years": 4,
    }
    prefs = {"roles": ["AI Engineer"], "locations": ["Remote"]}
    result = score_job(job, profile, prefs)
    assert 0 <= result["score"] <= 100
    assert result["technical_score"] > 0
    assert "Python" in result["matching_skills"]
    assert result["reasons"]
    assert result["evidence"]["candidate_years"] == 4


def test_missing_skills_are_reported():
    job = {"title": "Rust Engineer", "description": "Rust and Kubernetes", "requirements": ["Rust", "Kubernetes"], "location": "Remote"}
    profile = {"skills": ["Python"], "education": [], "projects": [], "experience_years": 1}
    result = score_job(job, profile, {"roles": [], "locations": []})
    assert "Rust" in result["missing_skills"]
    assert result["concerns"]
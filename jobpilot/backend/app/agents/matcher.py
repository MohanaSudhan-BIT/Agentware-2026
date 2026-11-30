from typing import Any

from app.agents.base import clamp, extract_skills, normalize_text


def _requirement_text(job: dict[str, Any]) -> str:
    parts = [job.get("title", ""), job.get("description", "")]
    parts.extend(job.get("requirements", []))
    parts.extend(job.get("preferred_skills", []))
    return " ".join(str(p) for p in parts)


def score_job(job: dict[str, Any], profile: dict[str, Any], prefs: dict[str, Any]) -> dict[str, Any]:
    profile_skills = {s.lower() for s in profile.get("skills", [])}
    job_skills = extract_skills(_requirement_text(job))
    job_skills_lower = {s.lower() for s in job_skills}
    matching = sorted([s for s in job_skills if s.lower() in profile_skills], key=str.lower)
    missing = sorted([s for s in job_skills if s.lower() not in profile_skills], key=str.lower)
    technical = 100.0 if not job_skills else (len(matching) / len(job_skills)) * 100
    education = 100.0 if profile.get("education") else 40.0
    project_skills = set()
    for project in profile.get("projects", []):
        project_skills.update(str(s).lower() for s in project.get("skills", []))
    project_overlap = len(project_skills & job_skills_lower)
    projects = clamp(project_overlap * 20)
    experience = 100.0
    required_years = 0
    text = _requirement_text(job).lower()
    for token in ("senior", "lead", "principal", "staff"):
        if token in text:
            required_years = max(required_years, 5)
    if "junior" in text or "graduate" in text or "intern" in text:
        required_years = 0
    candidate_years = float(profile.get("experience_years", 0) or 0)
    if required_years:
        experience = clamp((candidate_years / required_years) * 100)
    role = 60.0
    role_tokens = [r.lower() for r in prefs.get("roles", [])]
    title = normalize_text(job.get("title", ""))
    if any(token in title for token in role_tokens):
        role = 100.0
    elif any(token in title for token in ("engineer", "developer", "architect")):
        role = 75.0
    location = 60.0
    preferred_locations = [str(x).lower() for x in prefs.get("locations", [])]
    job_location = normalize_text(job.get("location", ""))
    arrangement = normalize_text(job.get("work_arrangement", ""))
    if "remote" in preferred_locations and ("remote" in job_location or arrangement == "remote"):
        location = 100.0
    elif any(loc and loc in job_location for loc in preferred_locations):
        location = 100.0
    score = (
        technical * 0.35
        + education * 0.15
        + projects * 0.20
        + experience * 0.15
        + role * 0.10
        + location * 0.05
    )
    reasons = []
    concerns = []
    suggestions = []
    if matching:
        reasons.append(f"Matched skills: {', '.join(matching[:6])}")
    if role == 100:
        reasons.append("Role title aligns with configured preferences")
    if location == 100:
        reasons.append("Location or work arrangement matches preferences")
    if missing:
        concerns.append(f"Missing skills: {', '.join(missing[:6])}")
        suggestions.append(f"Highlight transferable experience for {', '.join(missing[:3])}")
    if experience < 70:
        concerns.append("Experience requirement may be higher than profile")
    if not profile.get("education"):
        concerns.append("Education details are missing")
    return {
        "score": round(score, 1),
        "technical_score": round(technical, 1),
        "education_score": round(education, 1),
        "projects_score": round(projects, 1),
        "experience_score": round(experience, 1),
        "role_score": round(role, 1),
        "location_score": round(location, 1),
        "matching_skills": matching,
        "missing_skills": missing,
        "reasons": reasons or ["No strong skill overlap found"],
        "concerns": concerns,
        "suggestions": suggestions or ["Review the job description manually"],
        "evidence": {
            "job_skills": job_skills,
            "profile_skills": sorted(profile_skills),
            "required_years": required_years,
            "candidate_years": candidate_years,
        },
    }
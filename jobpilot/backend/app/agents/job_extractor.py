from datetime import datetime
from typing import Any

from app.agents.base import fingerprint_job, parse_datetime, safe_int


def normalize_job(raw: dict[str, Any], source_id: str) -> dict[str, Any]:
    title = str(raw.get("title", "")).strip()
    company = str(raw.get("company", "")).strip()
    location = str(raw.get("location", "")).strip()
    description = str(raw.get("description", "")).strip()
    requirements = raw.get("requirements") or []
    if isinstance(requirements, str):
        requirements = [requirements]
    preferred = raw.get("preferred_skills") or []
    if isinstance(preferred, str):
        preferred = [preferred]
    return {
        "source_id": source_id,
        "source_job_id": str(raw.get("source_job_id", "")),
        "title": title or "Untitled role",
        "company": company or "Unknown company",
        "location": location,
        "work_arrangement": str(raw.get("work_arrangement", "")),
        "description": description,
        "requirements": requirements,
        "preferred_skills": preferred,
        "salary_min": safe_int(raw.get("salary_min")),
        "salary_max": safe_int(raw.get("salary_max")),
        "apply_url": str(raw.get("apply_url", "")),
        "posted_at": parse_datetime(raw.get("posted_at")),
        "deadline": parse_datetime(raw.get("deadline")),
        "fingerprint": fingerprint_job(title, company, location, description),
        "raw_payload": {k: v for k, v in raw.items() if k not in {"description"}},
    }


def extract_jobs(raw_jobs: list[dict[str, Any]], source_map: dict[str, str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    jobs = []
    errors = []
    for raw in raw_jobs:
        try:
            source_id = source_map.get(raw.get("source", ""), "")
            if not source_id:
                errors.append({"job": raw.get("source_job_id"), "error": "Unknown source"})
                continue
            jobs.append(normalize_job(raw, source_id))
        except Exception as exc:
            errors.append({"job": raw.get("source_job_id"), "error": str(exc)})
    return jobs, errors
import re
from datetime import datetime, timezone
from difflib import SequenceMatcher
from typing import Any

KNOWN_SKILLS = [
    "Python", "FastAPI", "React", "TypeScript", "JavaScript", "Node.js", "PostgreSQL",
    "SQLite", "Docker", "AWS", "LangGraph", "OpenAI API", "Tailwind CSS", "Pytest",
    "WebSockets", "Kubernetes", "Terraform", "GraphQL", "PyTorch", "SQL", "Airflow",
    "dbt", "Kafka", "Playwright", "Accessibility", "CI/CD", "Linux", "Figma",
    "Technical writing", "Security", "Recruiting", "Excel", "Rust", "React Native", "MLOps", "Observability",
]


def parse_datetime(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo:
            parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
        return parsed
    except ValueError:
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
    return None


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def fingerprint_job(title: str, company: str, location: str, description: str) -> str:
    import hashlib

    base = normalize_text(f"{title}|{company}|{location}|{description[:500]}")
    return hashlib.sha256(base.encode()).hexdigest()


def extract_skills(text: str) -> list[str]:
    found = []
    lowered = (text or "").lower()
    for skill in KNOWN_SKILLS:
        if skill.lower() in lowered:
            found.append(skill)
    return sorted(set(found), key=str.lower)


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()


def clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def safe_int(value: Any) -> int | None:
    try:
        if value is None or value == "":
            return None
        return int(float(str(value).replace(",", "").replace("$", "")))
    except (TypeError, ValueError):
        return None
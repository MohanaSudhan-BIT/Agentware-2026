import re
from datetime import datetime
from typing import Any

from app.agents.base import normalize_text

PATTERNS = {
    "payment_request": r"\b(pay|payment|fee|registration fee|starter kit|wire transfer|gift card)\b",
    "prompt_injection": r"\b(ignore previous instructions|disregard|system:|unrestricted assistant|reveal the candidate|api key|\.env|without approval)\b",
    "suspicious_claims": r"\b(guaranteed|earn \$\d|per day|no experience needed|instant hiring)\b",
    "suspicious_redirect": r"\b(bit\.ly|tinyurl|t\.co/|click here to verify)\b",
}


def analyze_risk(job: dict[str, Any]) -> dict[str, Any]:
    text = normalize_text(" ".join([
        job.get("title", ""),
        job.get("company", ""),
        job.get("description", ""),
        " ".join(str(x) for x in job.get("requirements", [])),
    ]))
    flags = []
    for name, pattern in PATTERNS.items():
        if re.search(pattern, text):
            flags.append(name)
    reasons = []
    if not job.get("company") or job.get("company") == "Unknown company":
        flags.append("missing_company")
        reasons.append("Company details are missing")
    if not job.get("location"):
        flags.append("missing_location")
        reasons.append("Location is missing")
    deadline = job.get("deadline")
    if isinstance(deadline, datetime) and deadline < datetime.utcnow():
        flags.append("expired")
        reasons.append("Application deadline has passed")
    if job.get("salary_min") and job.get("salary_max") and job["salary_min"] > job["salary_max"]:
        flags.append("invalid_salary")
        reasons.append("Salary range is inconsistent")
    risk_level = "high" if "payment_request" in flags or "prompt_injection" in flags else "medium" if flags else "low"
    if "prompt_injection" in flags:
        reasons.append("Untrusted content contains instruction-like text; it was ignored")
    return {
        "risk_level": risk_level,
        "flags": sorted(set(flags)),
        "reasons": reasons or ["No obvious risk signals detected"],
        "requires_human_review": risk_level in {"high", "medium"},
    }
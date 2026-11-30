from typing import Any

from app.agents.base import normalize_text, similarity


def job_key(job: dict[str, Any]) -> str:
    return normalize_text(f"{job.get('title', '')}|{job.get('company', '')}|{job.get('location', '')}")


def detect_duplicates(jobs: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    unique = []
    duplicates = []
    seen_fingerprints = {}
    seen_urls = {}
    seen_keys = {}
    for job in jobs:
        fingerprint = job.get("fingerprint", "")
        url = job.get("apply_url", "")
        key = job_key(job)
        duplicate_of = None
        if fingerprint and fingerprint in seen_fingerprints:
            duplicate_of = seen_fingerprints[fingerprint]
        elif url and url in seen_urls:
            duplicate_of = seen_urls[url]
        elif key in seen_keys and similarity(job.get("description", ""), seen_keys[key].get("description", "")) > 0.82:
            duplicate_of = seen_keys[key]["id"]
        if duplicate_of:
            job["duplicate_of"] = duplicate_of
            job["status"] = "duplicate"
            duplicates.append(job)
            continue
        job["id"] = job.get("id") or fingerprint or key
        job["status"] = "discovered"
        unique.append(job)
        if fingerprint:
            seen_fingerprints[fingerprint] = job["id"]
        if url:
            seen_urls[url] = job["id"]
        seen_keys[key] = job
    return unique, duplicates
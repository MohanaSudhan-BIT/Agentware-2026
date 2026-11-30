from datetime import datetime, timezone
from typing import Any

import httpx

from app.config import get_settings
from app.sources.base import BaseConnector


class ArbeitnowSource(BaseConnector):
    name = "arbeitnow"
    mode = "live"

    def __init__(self) -> None:
        self.settings = get_settings()
        self.url = "https://www.arbeitnow.com/api/job-board-api"

    async def health(self) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self.settings.jobpilot_http_timeout) as client:
                response = await client.get(self.url)
                response.raise_for_status()
            return {"name": self.name, "mode": self.mode, "health": "connected", "error": ""}
        except Exception as exc:
            return {"name": self.name, "mode": self.mode, "health": "unavailable", "error": str(exc)}

    async def search(self, prefs: dict[str, Any]) -> list[dict[str, Any]]:
        async with httpx.AsyncClient(timeout=self.settings.jobpilot_http_timeout) as client:
            response = await client.get(self.url)
            response.raise_for_status()
            payload = response.json()
        jobs = []
        for item in payload.get("data", []):
            jobs.append(
                {
                    "source": self.name,
                    "source_job_id": str(item.get("slug", "")),
                    "title": item.get("title", ""),
                    "company": item.get("company_name", ""),
                    "location": item.get("location", ""),
                    "work_arrangement": "remote" if item.get("remote") else "",
                    "description": item.get("description", ""),
                    "requirements": item.get("tags", []),
                    "preferred_skills": [],
                    "salary_min": None,
                    "salary_max": None,
                    "apply_url": item.get("url", ""),
                    "posted_at": datetime.now(timezone.utc).isoformat(),
                    "deadline": None,
                }
            )
        return jobs
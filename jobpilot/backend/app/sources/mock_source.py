import json
from pathlib import Path
from typing import Any

from app.sources.base import BaseConnector


class MockSource(BaseConnector):
    name = "mock"
    mode = "demo"

    def __init__(self) -> None:
        self.path = Path(__file__).resolve().parents[1] / "data" / "demo_jobs.json"

    async def health(self) -> dict[str, Any]:
        return {"name": self.name, "mode": self.mode, "health": "demo_mode", "error": ""}

    async def search(self, prefs: dict[str, Any]) -> list[dict[str, Any]]:
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return data.get("jobs", [])


class MaliciousSource(BaseConnector):
    name = "malicious-fixtures"
    mode = "demo"

    def __init__(self) -> None:
        self.path = Path(__file__).resolve().parents[1] / "data" / "malicious_jobs.json"

    async def health(self) -> dict[str, Any]:
        return {"name": self.name, "mode": self.mode, "health": "demo_mode", "error": ""}

    async def search(self, prefs: dict[str, Any]) -> list[dict[str, Any]]:
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return data.get("jobs", [])
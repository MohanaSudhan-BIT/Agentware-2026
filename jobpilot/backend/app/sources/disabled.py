from typing import Any

from app.sources.base import BaseConnector


class DisabledConnector(BaseConnector):
    mode = "disabled"

    def __init__(self, name: str, reason: str) -> None:
        self.name = name
        self.reason = reason

    async def health(self) -> dict[str, Any]:
        return {"name": self.name, "mode": self.mode, "health": "disabled", "error": self.reason}

    async def search(self, prefs: dict[str, Any]) -> list[dict[str, Any]]:
        return []
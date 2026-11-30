from typing import Any, Protocol


class SourceConnector(Protocol):
    name: str
    mode: str

    async def health(self) -> dict[str, Any]: ...

    async def search(self, prefs: dict[str, Any]) -> list[dict[str, Any]]: ...


class BaseConnector:
    name = "base"
    mode = "disabled"

    async def health(self) -> dict[str, Any]:
        return {"name": self.name, "mode": self.mode, "health": "available", "error": ""}

    async def search(self, prefs: dict[str, Any]) -> list[dict[str, Any]]:
        return []
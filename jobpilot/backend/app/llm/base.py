from typing import Any, Protocol


class LLMProvider(Protocol):
    name: str
    mode: str

    async def complete_json(
        self, system: str, payload: dict[str, Any], schema_hint: str = ""
    ) -> dict[str, Any]: ...


class BaseLLM:
    name = "base"
    mode = "demo"

    async def complete_json(
        self, system: str, payload: dict[str, Any], schema_hint: str = ""
    ) -> dict[str, Any]:
        raise NotImplementedError
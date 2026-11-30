import json
from typing import Any

import httpx

from app.config import get_settings
from app.llm.base import BaseLLM


class OpenRouterProvider(BaseLLM):
    name = "openrouter"
    mode = "live"

    def __init__(self) -> None:
        self.settings = get_settings()
        self.model = self.settings.openrouter_model or "openai/gpt-4o-mini"

    async def complete_json(
        self, system: str, payload: dict[str, Any], schema_hint: str = ""
    ) -> dict[str, Any]:
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(payload, default=str)},
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }
        async with httpx.AsyncClient(timeout=self.settings.jobpilot_http_timeout) as client:
            response = await client.post(
                f"{self.settings.openrouter_base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.settings.openrouter_api_key}"},
                json=body,
            )
            response.raise_for_status()
            data = response.json()
        content = data["choices"][0]["message"]["content"]
        return json.loads(content)
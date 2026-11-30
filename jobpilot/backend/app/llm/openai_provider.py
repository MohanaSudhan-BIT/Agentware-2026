import json
from typing import Any

import httpx

from app.config import get_settings
from app.llm.base import BaseLLM


class OpenAIProvider(BaseLLM):
    name = "openai"
    mode = "live"

    def __init__(self) -> None:
        self.settings = get_settings()
        self.model = self.settings.openai_model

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
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.settings.openai_api_key}"},
                json=body,
            )
            response.raise_for_status()
            data = response.json()
        content = data["choices"][0]["message"]["content"]
        return json.loads(content)
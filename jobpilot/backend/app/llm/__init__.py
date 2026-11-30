from app.config import get_settings
from app.llm.base import BaseLLM
from app.llm.demo_engine import DemoEngine
from app.llm.openai_provider import OpenAIProvider
from app.llm.openrouter import OpenRouterProvider


def build_llm() -> BaseLLM:
    settings = get_settings()
    if settings.openrouter_api_key:
        return OpenRouterProvider()
    if settings.openai_api_key:
        return OpenAIProvider()
    return DemoEngine()
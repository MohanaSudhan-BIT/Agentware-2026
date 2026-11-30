import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.config import get_settings
from app.llm import build_llm
from app.agents.cover_letter import generate_cover_letter


async def main() -> None:
    settings = get_settings()
    llm = build_llm()
    result = await generate_cover_letter(
        {"full_name": "Test", "skills": ["Python"]},
        {"title": "Engineer", "company": "TestCo"},
    )
    print({"mode": llm.mode, "configured_ai_mode": settings.ai_mode, "content_length": len(result["content"]), "generation_mode": result["mode"]})


if __name__ == "__main__":
    asyncio.run(main())
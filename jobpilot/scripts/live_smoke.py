import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.sources.arbeitnow import ArbeitnowSource


async def main() -> None:
    source = ArbeitnowSource()
    health = await source.health()
    print(health)
    if health["health"] != "connected":
        raise SystemExit(1)
    jobs = await source.search({})
    print(f"Discovered {len(jobs)} jobs")
    if not jobs:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
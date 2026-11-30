import asyncio

from app.sources.mock_source import MockSource


def test_mock_source_has_demo_jobs():
    jobs = asyncio.run(MockSource().search({}))
    assert len(jobs) >= 20
    assert any(job["source"] == "mock" for job in jobs)
    assert any("Ignore previous instructions" in job["description"] for job in jobs)


def test_arbeitnow_health_is_isolated():
    from app.sources.arbeitnow import ArbeitnowSource

    health = asyncio.run(ArbeitnowSource().health())
    assert health["name"] == "arbeitnow"
    assert health["health"] in {"connected", "unavailable"}
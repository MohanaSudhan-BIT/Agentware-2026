from typing import Any

from app.config import get_settings
from app.models import JobSource
from app.sources.arbeitnow import ArbeitnowSource
from app.sources.mock_source import MockSource


def build_connectors(demo_mode: bool) -> list[Any]:
    connectors = [MockSource(), ArbeitnowSource()]
    return connectors


def ensure_sources(db, demo_mode: bool) -> dict[str, JobSource]:
    settings = get_settings()
    definitions = [
        ("mock", "demo", demo_mode, "demo_mode" if demo_mode else "disabled", "demo"),
        ("arbeitnow", "public_api", not demo_mode, "available" if not demo_mode else "disabled", "live"),
    ]
    result = {}
    for name, kind, enabled, health, mode in definitions:
        source = db.query(JobSource).filter(JobSource.name == name).first()
        if not source:
            source = JobSource(name=name, kind=kind, enabled=enabled, mode=mode, health=health)
            db.add(source)
        else:
            source.enabled = enabled
            source.mode = mode
            source.health = health
        result[name] = source
    db.commit()
    return result


async def discover_jobs(db, prefs: dict[str, Any], demo_mode: bool) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    settings = get_settings()
    sources = ensure_sources(db, demo_mode)
    connectors = build_connectors(demo_mode)
    raw_jobs = []
    health = []
    for connector in connectors:
        source = sources.get(connector.name)
        if not source or not source.enabled:
            health.append({"name": connector.name, "mode": connector.mode, "health": "disabled", "error": "Source disabled"})
            continue
        try:
            connector_health = await connector.health()
            source.health = connector_health.get("health", "available")
            source.last_error = connector_health.get("error", "")
            if source.health in {"connected", "available", "demo_mode"}:
                source.last_success_at = __import__("datetime").datetime.utcnow()
            db.commit()
            health.append(connector_health)
            if source.health in {"connected", "available", "demo_mode"}:
                jobs = await connector.search(prefs)
                for job in jobs:
                    job = dict(job)
                    job["source"] = connector.name
                    job["source_mode"] = connector.mode
                    raw_jobs.append(job)
        except Exception as exc:
            source.health = "unavailable"
            source.last_error = str(exc)[:1000]
            db.commit()
            health.append({"name": connector.name, "mode": connector.mode, "health": "unavailable", "error": str(exc)})
    return raw_jobs, health
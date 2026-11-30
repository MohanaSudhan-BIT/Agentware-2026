from typing import Any, TypedDict


class JobPilotState(TypedDict, total=False):
    run_id: str
    user_id: str
    profile: dict[str, Any]
    prefs: dict[str, Any]
    raw_jobs: list[dict[str, Any]]
    jobs: list[dict[str, Any]]
    duplicates: list[dict[str, Any]]
    risks: list[dict[str, Any]]
    matches: list[dict[str, Any]]
    drafts: list[dict[str, Any]]
    approvals: list[dict[str, Any]]
    report: dict[str, Any]
    health: list[dict[str, Any]]
    errors: list[dict[str, Any]]
    current_node: str
    demo_mode: bool
    ai_mode: str
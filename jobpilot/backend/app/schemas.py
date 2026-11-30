from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserOut(ORMModel):
    id: str
    email: str
    display_name: str
    is_demo: bool


class ResumeOut(ORMModel):
    id: str
    filename: str
    mime: str
    extracted_text: str
    uploaded_at: datetime


class ProfileUpdate(BaseModel):
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    summary: str | None = None
    experience_years: float | None = None
    education: list[Any] | None = None
    projects: list[Any] | None = None
    certifications: list[Any] | None = None
    skills: list[str] | None = None


class ProfileOut(ORMModel):
    id: str
    full_name: str
    email: str
    phone: str
    location: str
    summary: str
    experience_years: float
    education: list[Any]
    projects: list[Any]
    certifications: list[Any]
    missing_fields: list[Any]
    updated_at: datetime


class PreferenceUpdate(BaseModel):
    roles: list[str] | None = None
    locations: list[str] | None = None
    work_arrangements: list[str] | None = None
    min_salary: int | None = None
    max_salary: int | None = None
    experience_min: int | None = None
    experience_max: int | None = None
    keywords: list[str] | None = None
    exclude_keywords: list[str] | None = None
    score_threshold: float | None = None
    max_jobs_per_run: int | None = None
    schedule_cron: str | None = None


class PreferenceOut(ORMModel):
    id: str
    roles: list[Any]
    locations: list[Any]
    work_arrangements: list[Any]
    min_salary: int | None
    max_salary: int | None
    experience_min: int
    experience_max: int
    keywords: list[Any]
    exclude_keywords: list[Any]
    score_threshold: float
    max_jobs_per_run: int
    schedule_cron: str
    updated_at: datetime


class JobOut(ORMModel):
    id: str
    title: str
    company: str
    location: str
    work_arrangement: str
    description: str
    requirements: list[Any]
    preferred_skills: list[Any]
    salary_min: int | None
    salary_max: int | None
    apply_url: str
    posted_at: datetime | None
    deadline: datetime | None
    status: str
    created_at: datetime
    source_id: str
    source_job_id: str
    source_name: str = ""
    source_mode: str = ""
    data_mode: str = "live"


class JobSearchRequest(BaseModel):
    query: str = ""
    limit: int = 20
    source: str = "all"


class MatchOut(ORMModel):
    id: str
    job_id: str
    score: float
    technical_score: float
    education_score: float
    projects_score: float
    experience_score: float
    role_score: float
    location_score: float
    matching_skills: list[Any]
    missing_skills: list[Any]
    reasons: list[Any]
    concerns: list[Any]
    suggestions: list[Any]
    evidence: dict[str, Any]
    created_at: datetime


class ApplicationUpdate(BaseModel):
    status: str | None = None
    notes: str | None = None


class ApplicationOut(ORMModel):
    id: str
    job_id: str
    status: str
    notes: str
    submitted_at: datetime | None
    updated_at: datetime
    resume_draft_id: str | None
    cover_letter_id: str | None
    approval_id: str | None


class ApprovalOut(ORMModel):
    id: str
    application_id: str
    job_id: str
    action: str
    company: str
    external_destination: str
    data_shared: list[Any]
    status: str
    expires_at: datetime
    decided_at: datetime | None
    decision_reason: str
    created_at: datetime


class ApprovalDecision(BaseModel):
    reason: str = ""


class ResumeCustomizeRequest(BaseModel):
    application_id: str
    job_id: str


class CoverLetterRequest(BaseModel):
    application_id: str
    job_id: str
    tone: str = "professional"


class AgentActionRequest(BaseModel):
    reason: str = ""
    actor: str = "local-user"


class AgentRunOut(ORMModel):
    id: str
    trigger: str
    status: str
    current_node: str
    started_at: datetime
    finished_at: datetime | None
    error: str
    jobs_discovered: int
    jobs_evaluated: int
    matches: int
    drafts: int
    demo_mode: bool
    ai_mode: str


class AgentLogOut(ORMModel):
    id: str
    run_id: str
    timestamp: datetime
    agent: str
    action: str
    input_summary: str
    tool_name: str
    decision: str
    result_summary: str
    duration_ms: int
    success: bool
    error: str


class AgentStatusOut(BaseModel):
    status: str
    current_node: str
    active_run_id: str | None
    last_run_at: datetime | None
    next_run_at: datetime | None
    scheduler_enabled: bool
    emergency_stop: bool
    emergency_reason: str
    emergency_actor: str
    emergency_triggered_at: datetime | None
    demo_mode: bool
    ai_mode: str
    data_mode: str
    connected_sources: int
    source_health: list[dict[str, Any]]


class DashboardStats(BaseModel):
    total_jobs: int
    jobs_analyzed: int
    excellent_matches: int
    applications_prepared: int
    pending_approvals: int
    applications_submitted: int
    match_distribution: list[dict[str, Any]]
    application_progress: list[dict[str, Any]]
    latest_jobs: list[JobOut]
    recent_actions: list[AgentLogOut]
    data_mode: str


class DailyReportOut(ORMModel):
    id: str
    report_date: str
    metrics: dict[str, Any]
    errors: list[Any]
    created_at: datetime


class HealthOut(BaseModel):
    status: str
    database: str
    demo_mode: bool
    ai_mode: str
    version: str


class MessageOut(BaseModel):
    message: str
    data_mode: str = "live"
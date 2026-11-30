export type AgentStatus = {
  status: string
  current_node: string
  active_run_id: string | null
  last_run_at: string | null
  next_run_at: string | null
  scheduler_enabled: boolean
  emergency_stop: boolean
  emergency_reason: string
  emergency_actor: string
  emergency_triggered_at: string | null
  demo_mode: boolean
  ai_mode: string
  data_mode: string
  connected_sources: number
  source_health: { name: string; mode: string; health: string; error: string }[]
}

export type Job = {
  id: string
  title: string
  company: string
  location: string
  work_arrangement: string
  description: string
  requirements: string[]
  preferred_skills: string[]
  salary_min: number | null
  salary_max: number | null
  apply_url: string
  posted_at: string | null
  deadline: string | null
  status: string
  created_at: string
  source_id: string
  source_job_id: string
  source_name?: string
  source_mode?: string
  data_mode?: string
}

export type Match = {
  id: string
  job_id: string
  score: number
  technical_score: number
  education_score: number
  projects_score: number
  experience_score: number
  role_score: number
  location_score: number
  matching_skills: string[]
  missing_skills: string[]
  reasons: string[]
  concerns: string[]
  suggestions: string[]
  evidence: Record<string, unknown>
  created_at: string
}

export type Application = {
  id: string
  job_id: string
  status: string
  notes: string
  submitted_at: string | null
  updated_at: string
  resume_draft_id: string | null
  cover_letter_id: string | null
  approval_id: string | null
}

export type Approval = {
  id: string
  application_id: string
  job_id: string
  action: string
  company: string
  external_destination: string
  data_shared: string[]
  status: string
  expires_at: string
  decided_at: string | null
  decision_reason: string
  created_at: string
}

export type AgentRun = {
  id: string
  trigger: string
  status: string
  current_node: string
  started_at: string
  finished_at: string | null
  error: string
  jobs_discovered: number
  jobs_evaluated: number
  matches: number
  drafts: number
  demo_mode: boolean
  ai_mode: string
}

export type AgentLog = {
  id: string
  run_id: string
  timestamp: string
  agent: string
  action: string
  input_summary: string
  tool_name: string
  decision: string
  result_summary: string
  duration_ms: number
  success: boolean
  error: string
}

export type DashboardStats = {
  total_jobs: number
  jobs_analyzed: number
  excellent_matches: number
  applications_prepared: number
  pending_approvals: number
  applications_submitted: number
  match_distribution: { bucket: string; count: number }[]
  application_progress: { status: string; count: number }[]
  latest_jobs: Job[]
  recent_actions: AgentLog[]
  data_mode: string
}

export type Profile = {
  id: string
  full_name: string
  email: string
  phone: string
  location: string
  summary: string
  experience_years: number
  education: Record<string, unknown>[]
  projects: Record<string, unknown>[]
  certifications: Record<string, unknown>[]
  missing_fields: string[]
  updated_at: string
  skills: string[]
}

export type Preferences = {
  id: string
  roles: string[]
  locations: string[]
  work_arrangements: string[]
  min_salary: number | null
  max_salary: number | null
  experience_min: number
  experience_max: number
  keywords: string[]
  exclude_keywords: string[]
  score_threshold: number
  max_jobs_per_run: number
  schedule_cron: string
  updated_at: string
}

export type Resume = {
  id: string
  filename: string
  mime: string
  extracted_text: string
  uploaded_at: string
}

export type DailyReport = {
  id: string
  report_date: string
  metrics: Record<string, number>
  errors: Record<string, unknown>[]
  created_at: string
}
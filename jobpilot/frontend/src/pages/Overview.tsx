import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Activity, ArrowRight, Bot, BriefcaseBusiness, CheckCircle2, Clock3, FileText, ShieldAlert } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../lib/api'
import { DashboardStats, AgentStatus } from '../types/api'
import { formatDate, scoreColor, statusColor } from '../lib/format'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader, StatCard } from '../components/ui/Card'
import { EmergencyButton } from '../components/agent/EmergencyButton'

const COLORS = ['#2F6BFF', '#7C4DFF', '#22D3EE', '#34D399', '#FBBF24', '#FB7185']

export default function Overview() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [status, setStatus] = useState<AgentStatus | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get<AgentStatus>('/api/agent/status').then(setStatus).catch((err) => setError(err.message))
  }, [])

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const [jobs, matches, apps, approvals, logs] = await Promise.all([
          api.get<import('../types/api').Job[]>('/api/jobs?limit=100'),
          api.get<import('../types/api').Match[]>('/api/matches?limit=100'),
          api.get<import('../types/api').Application[]>('/api/applications'),
          api.get<import('../types/api').Approval[]>('/api/approvals'),
          api.get<import('../types/api').AgentLog[]>('/api/agent/logs?limit=8'),
        ])
        if (!active) return
        const buckets = [
          { bucket: '0-39', count: matches.filter((m) => m.score < 40).length },
          { bucket: '40-59', count: matches.filter((m) => m.score >= 40 && m.score < 60).length },
          { bucket: '60-74', count: matches.filter((m) => m.score >= 60 && m.score < 75).length },
          { bucket: '75-84', count: matches.filter((m) => m.score >= 75 && m.score < 85).length },
          { bucket: '85-100', count: matches.filter((m) => m.score >= 85).length },
        ]
        const statuses = ['discovered', 'shortlisted', 'draft_prepared', 'awaiting_approval', 'approved', 'submitted']
        setStats({
          total_jobs: jobs.length,
          jobs_analyzed: matches.length,
          excellent_matches: matches.filter((m) => m.score >= 85).length,
          applications_prepared: apps.filter((a) => a.resume_draft_id).length,
          pending_approvals: approvals.filter((a) => a.status === 'pending').length,
          applications_submitted: apps.filter((a) => a.status === 'submitted').length,
          match_distribution: buckets,
          application_progress: statuses.map((s) => ({ status: s, count: apps.filter((a) => a.status === s).length })),
          latest_jobs: jobs.slice(0, 5),
          recent_actions: logs,
          data_mode: 'demo',
        })
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : 'Failed to load dashboard')
      }
    }
    load()
    const timer = window.setInterval(load, 15000)
    return () => {
      active = false
      window.clearInterval(timer)
    }
  }, [])

  if (error && !stats) return <ErrorState message={error} />
  if (!stats) return <Loading />

  return (
    <div>
      <PageHeader
        title="Mission Overview"
        subtitle="Live backend metrics from the autonomous agent."
        actions={<Link className="btn-primary" to="/agent"><Bot size={16} /> Agent Control</Link>}
      />
      <div className="stagger-grid grid gap-3 sm:grid-cols-2 xl:grid-cols-6">
        <StatCard label="Jobs discovered" value={stats.total_jobs} hint="All stored listings" />
        <StatCard label="Jobs analyzed" value={stats.jobs_analyzed} hint="Scored against profile" accent="text-violet-300" />
        <StatCard label="Excellent matches" value={stats.excellent_matches} hint="Score 85+" accent="text-emerald-300" />
        <StatCard label="Applications prepared" value={stats.applications_prepared} hint="Drafts generated" accent="text-cyan-300" />
        <StatCard label="Pending approvals" value={stats.pending_approvals} hint="Human gate" accent="text-amber-300" />
        <StatCard label="Applications submitted" value={stats.applications_submitted} hint="Manually confirmed" accent="text-rose-300" />
      </div>

      <div className="mt-4 grid gap-4 xl:grid-cols-3">
        <Card className="xl:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-white">Match distribution</h2>
            <Badge tone="bg-cyan-500/20 text-cyan-200">{stats.data_mode} data</Badge>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.match_distribution}>
                <CartesianGrid stroke="rgba(255,255,255,0.08)" vertical={false} />
                <XAxis dataKey="bucket" stroke="#8A9AB8" fontSize={12} />
                <YAxis stroke="#8A9AB8" fontSize={12} allowDecimals={false} />
                <Tooltip contentStyle={{ background: '#0B1226', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12 }} />
                <Bar dataKey="count" fill="#2F6BFF" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
        <Card>
          <h2 className="mb-4 font-semibold text-white">Application progress</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={stats.application_progress} dataKey="count" nameKey="status" innerRadius={45} outerRadius={80} paddingAngle={3}>
                  {stats.application_progress.map((entry, index) => <Cell key={entry.status} fill={COLORS[index % COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ background: '#0B1226', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-2 grid grid-cols-2 gap-2 text-xs">
            {stats.application_progress.map((item, index) => (
              <div key={item.status} className="flex items-center gap-2 text-ink-muted">
                <span className="h-2 w-2 rounded-full" style={{ background: COLORS[index % COLORS.length] }} />
                {item.status.replace('_', ' ')}: <span className="text-white">{item.count}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <div className="mt-4 grid gap-4 xl:grid-cols-3">
        <Card>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-semibold text-white">Agent status</h2>
            <Activity size={18} className="text-cyan-300" />
          </div>
          <div className="space-y-2 text-sm">
            <div className="flex items-center justify-between"><span className="text-ink-muted">State</span><Badge tone={statusColor(status?.status || 'idle')}>{status?.status || 'idle'}</Badge></div>
            <div className="flex items-center justify-between"><span className="text-ink-muted">Stage</span><span>{status?.current_node || '—'}</span></div>
            <div className="flex items-center justify-between"><span className="text-ink-muted">Last run</span><span>{formatDate(status?.last_run_at)}</span></div>
            <div className="flex items-center justify-between"><span className="text-ink-muted">Next run</span><span>{formatDate(status?.next_run_at)}</span></div>
            <div className="flex items-center justify-between"><span className="text-ink-muted">Sources</span><span>{status?.connected_sources ?? 0} connected</span></div>
          </div>
          <div className="mt-4"><EmergencyButton /></div>
        </Card>
        <Card>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-semibold text-white">Recent agent actions</h2>
            <Link to="/logs" className="text-xs text-cyan-300 hover:text-cyan-200">View all</Link>
          </div>
          {stats.recent_actions.length === 0 ? <EmptyState title="No actions yet" hint="Start the agent to generate a live trace." /> : (
            <div className="space-y-2">
              {stats.recent_actions.map((log) => (
                <div key={log.id} className="panel-soft p-3">
                  <div className="flex items-center justify-between gap-2 text-xs text-ink-muted"><span>{log.agent}</span><span>{formatDate(log.timestamp)}</span></div>
                  <div className="mt-1 text-sm text-white">{log.action}</div>
                  <div className="mt-1 line-clamp-2 text-xs text-ink-muted">{log.result_summary || log.error}</div>
                </div>
              ))}
            </div>
          )}
        </Card>
        <Card>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-semibold text-white">Latest opportunities</h2>
            <Link to="/jobs" className="text-xs text-cyan-300 hover:text-cyan-200">Explore</Link>
          </div>
          {stats.latest_jobs.length === 0 ? <EmptyState title="No jobs discovered" hint="Run the agent or search jobs." /> : (
            <div className="space-y-2">
              {stats.latest_jobs.map((job) => (
                <div key={job.id} className="panel-soft p-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="text-sm font-semibold text-white">{job.title}</div>
                    <Badge tone={statusColor(job.status)}>{job.status}</Badge>
                  </div>
                  <div className="mt-1 text-xs text-ink-muted">{job.company} · {job.location || 'Location unknown'}</div>
                  <a href={job.apply_url} target="_blank" rel="noreferrer" className="group mt-2 inline-flex items-center gap-1 text-xs text-cyan-300 transition-colors hover:text-cyan-200">Open listing <ArrowRight size={12} className="transition-transform duration-200 group-hover:translate-x-1" /></a>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
      <div className="stagger-grid mt-4 grid gap-3 sm:grid-cols-3">
        <div className="panel-interactive group flex items-center gap-3 p-4"><BriefcaseBusiness className="text-electric transition-transform duration-200 group-hover:scale-110" /><div><div className="text-sm font-semibold text-white">Discovery</div><div className="text-xs text-ink-muted">Independent connectors</div></div></div>
        <div className="panel-interactive group flex items-center gap-3 p-4"><FileText className="text-violet-300 transition-transform duration-200 group-hover:scale-110" /><div><div className="text-sm font-semibold text-white">Preparation</div><div className="text-xs text-ink-muted">DOCX and cover letters</div></div></div>
        <div className="panel-interactive group flex items-center gap-3 p-4"><ShieldAlert className="text-amber-300 transition-transform duration-200 group-hover:scale-110" /><div><div className="text-sm font-semibold text-white">Control</div><div className="text-xs text-ink-muted">Approval and kill switch</div></div></div>
      </div>
    </div>
  )
}
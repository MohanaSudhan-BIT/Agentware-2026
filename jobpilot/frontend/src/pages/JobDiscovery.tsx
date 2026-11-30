import { useEffect, useState } from 'react'
import { Search, Star } from 'lucide-react'
import { api } from '../lib/api'
import { AgentStatus, Job } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { formatDate, statusColor } from '../lib/format'

export default function JobDiscovery() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [query, setQuery] = useState('')
  const [source, setSource] = useState('all')
  const [demoMode, setDemoMode] = useState(true)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    setLoading(true)
    setError('')
    try {
      setJobs(await api.get<Job[]>(`/api/jobs?query=${encodeURIComponent(query)}&source=${source}&limit=100`))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load jobs')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    api.get<AgentStatus>('/api/agent/status')
      .then((status) => {
        setDemoMode(status.demo_mode)
        setSource(status.demo_mode ? 'all' : 'arbeitnow')
      })
      .catch(() => setSource('arbeitnow'))
  }, [])

  useEffect(() => { load() }, [source])

  async function search() {
    setBusy(true)
    setError('')
    setMessage('')
    try {
      const requested = source === 'all' ? (demoMode ? 'mock' : 'arbeitnow') : source
      const result = await api.post<{ discovered: number; saved: number; data_mode: string }>('/api/jobs/search', { query, limit: 20, source: requested })
      setMessage(`Discovered ${result.discovered}, saved ${result.saved} (${result.data_mode})`)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed')
    } finally {
      setBusy(false)
    }
  }

  async function shortlist(job: Job) {
    try {
      await api.post(`/api/jobs/${job.id}/shortlist`)
      setMessage(`${job.title} shortlisted`)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Shortlist failed')
    }
  }

  return (
    <div>
      <PageHeader title="Job Discovery" subtitle="Independent connectors, source health, and honest data-mode labels." actions={<button className="btn-primary" disabled={busy} onClick={search}><Search size={16} /> {busy ? 'Searching…' : 'Run discovery'}</button>} />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {message && <div className="mb-4 rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-3 text-sm text-cyan-100">{message}</div>}
      <Card className="mb-4">
        <div className="grid gap-3 sm:grid-cols-[1fr_180px_auto]">
          <input className="input" placeholder="Search title or company" value={query} onChange={(e) => setQuery(e.target.value)} />
          <select className="input" value={source} onChange={(e) => setSource(e.target.value)}>
            <option value="all">All sources</option>
            {!demoMode && <option value="mock" disabled>Demo source (disabled)</option>}
            {demoMode && <option value="mock">Demo source</option>}
            <option value="arbeitnow">Arbeitnow live</option>
          </select>
          <button className="btn-ghost" onClick={load}>Refresh</button>
        </div>
      </Card>
      {loading ? <Loading /> : jobs.length === 0 ? <EmptyState title="No jobs found" hint="Run discovery or start the autonomous agent." /> : (
        <div className="panel table-wrap">
          <table className="w-full min-w-[900px]">
            <thead><tr><th className="th">Role</th><th className="th">Company</th><th className="th">Location</th><th className="th">Salary</th><th className="th">Posted</th><th className="th">Status</th><th className="th">Data</th><th className="th">Actions</th></tr></thead>
            <tbody>
              {jobs.map((job) => (
                <tr key={job.id}>
                  <td className="td"><div className="font-semibold text-white">{job.title}</div><div className="line-clamp-1 max-w-sm text-xs text-ink-muted">{job.description}</div></td>
                  <td className="td">{job.company || 'Unknown'}</td>
                  <td className="td">{job.location || '—'}<div className="text-xs text-ink-muted">{job.work_arrangement}</div></td>
                  <td className="td">{job.salary_min || job.salary_max ? `${job.salary_min ?? '?'}–${job.salary_max ?? '?'}` : '—'}</td>
                  <td className="td">{formatDate(job.posted_at)}</td>
                  <td className="td"><Badge tone={statusColor(job.status)}>{job.status}</Badge></td>
                  <td className="td"><Badge tone={job.data_mode === 'demo' ? 'bg-amber-500/20 text-amber-200' : 'bg-emerald-500/20 text-emerald-200'}>{job.data_mode}</Badge></td>
                  <td className="td">
                    <div className="flex gap-2">
                      <button className="btn-ghost px-2 py-1 text-xs" onClick={() => shortlist(job)}><Star size={14} /> Shortlist</button>
                      {job.apply_url && <a className="btn-ghost px-2 py-1 text-xs" href={job.apply_url} target="_blank" rel="noreferrer">Open</a>}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
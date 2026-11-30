import { useEffect, useState } from 'react'
import { CheckCircle2 } from 'lucide-react'
import { api } from '../lib/api'
import { Application, Job } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { formatDate, statusColor } from '../lib/format'

const STATUSES = ['discovered', 'shortlisted', 'draft_prepared', 'awaiting_approval', 'approved', 'submitted', 'screening', 'interview', 'offer', 'rejected', 'accepted']

export default function ApplicationTracker() {
  const [apps, setApps] = useState<Application[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    setLoading(true)
    try {
      const [a, j] = await Promise.all([api.get<Application[]>('/api/applications'), api.get<Job[]>('/api/jobs?limit=200')])
      setApps(a)
      setJobs(j)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load applications')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])
  const jobMap = new Map(jobs.map((job) => [job.id, job]))

  async function update(app: Application, status: string) {
    setError('')
    setMessage('')
    try {
      await api.put(`/api/applications/${app.id}`, { status })
      setMessage('Application updated')
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Update failed')
    }
  }

  async function confirm(app: Application) {
    setError('')
    setMessage('')
    try {
      await api.post(`/api/applications/${app.id}/confirm-submission`)
      setMessage('Submission confirmed')
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Confirmation failed')
    }
  }

  if (error && !apps.length) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader title="Application Tracker" subtitle="Approval unlocks a prepared package. Submission is always a manual confirmation." />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {message && <div className="mb-4 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-100">{message}</div>}
      {apps.length === 0 ? <EmptyState title="No applications yet" hint="Run the agent to prepare drafts and approval requests." /> : (
        <div className="panel table-wrap">
          <table className="w-full min-w-[900px]">
            <thead><tr><th className="th">Role</th><th className="th">Company</th><th className="th">Status</th><th className="th">Updated</th><th className="th">Actions</th></tr></thead>
            <tbody>
              {apps.map((app) => {
                const job = jobMap.get(app.job_id)
                return (
                  <tr key={app.id}>
                    <td className="td font-semibold text-white">{job?.title || app.job_id}</td>
                    <td className="td">{job?.company || '—'}</td>
                    <td className="td"><Badge tone={statusColor(app.status)}>{app.status}</Badge></td>
                    <td className="td">{formatDate(app.updated_at)}</td>
                    <td className="td">
                      <div className="flex flex-wrap items-center gap-2">
                        <select className="input w-40 py-1 text-xs" value={app.status} onChange={(e) => update(app, e.target.value)}>
                          {STATUSES.map((status) => <option key={status} value={status}>{status}</option>)}
                        </select>
                        {app.status === 'approved' && <button className="btn-primary px-2 py-1 text-xs" onClick={() => confirm(app)}><CheckCircle2 size={14} /> I submitted this</button>}
                      </div>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
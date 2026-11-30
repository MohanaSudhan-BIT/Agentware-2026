import { useEffect, useState } from 'react'
import { Check, ShieldAlert, X } from 'lucide-react'
import { api } from '../lib/api'
import { Approval, Job } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { formatDate } from '../lib/format'

export default function ApprovalQueue() {
  const [approvals, setApprovals] = useState<Approval[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    setLoading(true)
    try {
      const [a, j] = await Promise.all([api.get<Approval[]>('/api/approvals'), api.get<Job[]>('/api/jobs?limit=200')])
      setApprovals(a)
      setJobs(j)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load approvals')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])
  const jobMap = new Map(jobs.map((job) => [job.id, job]))

  async function decide(approval: Approval, approve: boolean) {
    setBusy(approval.id)
    setError('')
    setMessage('')
    const reason = window.prompt(approve ? 'Approval note (optional)' : 'Rejection reason', approve ? 'Looks good' : 'Not a fit')
    if (reason === null) { setBusy(''); return }
    try {
      await api.post(`/api/approvals/${approval.id}/${approve ? 'approve' : 'reject'}`, { reason })
      setMessage(`${approve ? 'Approved' : 'Rejected'} ${approval.company}`)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Decision failed')
    } finally {
      setBusy('')
    }
  }

  if (error && !approvals.length) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader title="Approval Queue" subtitle="Human gate for external actions. Approvals are single-use and content-bound." actions={<Badge tone="bg-amber-500/20 text-amber-200"><ShieldAlert size={14} /> {approvals.filter((a) => a.status === 'pending').length} pending</Badge>} />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {message && <div className="mb-4 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-100">{message}</div>}
      {approvals.length === 0 ? <EmptyState title="No approval requests" hint="Run the agent to prepare applications and request approval." /> : (
        <div className="grid gap-3 lg:grid-cols-2">
          {approvals.map((approval) => {
            const job = jobMap.get(approval.job_id)
            return (
              <Card key={approval.id}>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="font-semibold text-white">{approval.action.replace('_', ' ')}</div>
                    <div className="text-xs text-ink-muted">{job?.title || approval.job_id} · {approval.company}</div>
                  </div>
                  <Badge tone={approval.status === 'pending' ? 'bg-amber-500/20 text-amber-200' : approval.status === 'approved' ? 'bg-emerald-500/20 text-emerald-200' : 'bg-rose-500/20 text-rose-200'}>{approval.status}</Badge>
                </div>
                <div className="mt-3 space-y-1 text-xs text-ink-muted">
                  <div>Destination: <span className="text-white">{approval.external_destination || '—'}</span></div>
                  <div>Data shared: <span className="text-white">{approval.data_shared.join(', ') || '—'}</span></div>
                  <div>Expires: <span className="text-white">{formatDate(approval.expires_at)}</span></div>
                  {approval.decision_reason && <div>Decision: <span className="text-white">{approval.decision_reason}</span></div>}
                </div>
                {approval.status === 'pending' && (
                  <div className="mt-4 flex gap-2">
                    <button className="btn-primary" disabled={!!busy} onClick={() => decide(approval, true)}><Check size={16} /> Approve</button>
                    <button className="btn-danger" disabled={!!busy} onClick={() => decide(approval, false)}><X size={16} /> Reject</button>
                  </div>
                )}
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}
import { useEffect, useState } from 'react'
import { Star } from 'lucide-react'
import { api } from '../lib/api'
import { Job } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { statusColor } from '../lib/format'

export default function SavedJobs() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get<Job[]>('/api/jobs?limit=200').then((data) => setJobs(data.filter((job) => job.status === 'shortlisted'))).catch((err) => setError(err.message)).finally(() => setLoading(false))
  }, [])

  if (error && !jobs.length) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader title="Saved Jobs" subtitle="Shortlisted opportunities. Removing a shortlist entry never deletes audit history." />
      {jobs.length === 0 ? <EmptyState title="No saved jobs" hint="Shortlist a job from discovery or run the agent." /> : (
        <div className="grid gap-3 lg:grid-cols-2">
          {jobs.map((job) => (
            <Card key={job.id}>
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="font-semibold text-white">{job.title}</div>
                  <div className="text-xs text-ink-muted">{job.company} · {job.location || '—'}</div>
                </div>
                <Badge tone={statusColor(job.status)}>{job.status}</Badge>
              </div>
              <p className="mt-3 line-clamp-3 text-sm text-ink-muted">{job.description}</p>
              <div className="mt-3 flex flex-wrap gap-2">
                {job.apply_url && <a className="btn-ghost px-3 py-1 text-xs" href={job.apply_url} target="_blank" rel="noreferrer">Open listing</a>}
                <span className="badge bg-violet-500/20 text-violet-200"><Star size={12} /> Saved</span>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
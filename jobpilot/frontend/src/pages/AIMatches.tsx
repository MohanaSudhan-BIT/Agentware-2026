import { useEffect, useState } from 'react'
import { Sparkles } from 'lucide-react'
import { api } from '../lib/api'
import { Job, Match } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { scoreColor } from '../lib/format'

export default function AIMatches() {
  const [matches, setMatches] = useState<Match[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.get<Match[]>('/api/matches?limit=100'), api.get<Job[]>('/api/jobs?limit=200')])
      .then(([m, j]) => { setMatches(m); setJobs(j) })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const jobMap = new Map(jobs.map((job) => [job.id, job]))

  if (error && !matches.length) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader title="AI Job Matches" subtitle="Weighted score with evidence. No arbitrary numbers." actions={<Badge tone="bg-violet-500/20 text-violet-200"><Sparkles size={14} /> Explainable</Badge>} />
      {matches.length === 0 ? <EmptyState title="No matches yet" hint="Run the agent to score discovered jobs." /> : (
        <div className="stagger-grid grid gap-4 xl:grid-cols-2">
          {matches.map((match) => {
            const job = jobMap.get(match.job_id)
            return (
              <Card key={match.id} className="hover:border-white/20 hover:shadow-card-hover">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="font-semibold text-white">{job?.title || 'Job'}</div>
                    <div className="text-xs text-ink-muted">{job?.company || 'Unknown'} · {job?.location || '—'}</div>
                  </div>
                  <div className={`text-3xl font-bold tabular-nums ${scoreColor(match.score)}`}>{Math.round(match.score)}<div className="text-right text-[10px] uppercase tracking-widest text-ink-muted">match</div></div>
                </div>
                <div className="mt-4 grid grid-cols-3 gap-2 text-xs">
                  {[
                    ['Technical', match.technical_score],
                    ['Education', match.education_score],
                    ['Projects', match.projects_score],
                    ['Experience', match.experience_score],
                    ['Role', match.role_score],
                    ['Location', match.location_score],
                  ].map(([label, value]) => {
                    const pct = Math.max(0, Math.min(100, Math.round(Number(value))))
                    return (
                      <div key={String(label)} className="panel-soft p-2.5">
                        <div className="flex items-center justify-between text-ink-muted">
                          <span>{label}</span>
                          <span className="font-semibold tabular-nums text-white">{pct}%</span>
                        </div>
                        <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                          <div
                            className="h-full origin-left rounded-full bg-gradient-to-r from-electric to-cyan animate-bar-grow"
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
                <div className="mt-4 grid gap-3 sm:grid-cols-2">
                  <div>
                    <div className="mb-1 text-xs font-semibold uppercase tracking-wider text-emerald-300">Matching skills</div>
                    <div className="flex flex-wrap gap-1">{match.matching_skills.length ? match.matching_skills.map((s) => <Badge key={s} tone="bg-emerald-500/20 text-emerald-200">{s}</Badge>) : <span className="text-xs text-ink-muted">None</span>}</div>
                  </div>
                  <div>
                    <div className="mb-1 text-xs font-semibold uppercase tracking-wider text-rose-300">Missing skills</div>
                    <div className="flex flex-wrap gap-1">{match.missing_skills.length ? match.missing_skills.map((s) => <Badge key={s} tone="bg-rose-500/20 text-rose-200">{s}</Badge>) : <span className="text-xs text-ink-muted">None</span>}</div>
                  </div>
                </div>
                <div className="mt-4 space-y-2 text-sm">
                  <div><span className="text-emerald-300">Why: </span><span className="text-ink-muted">{match.reasons.join(' ')}</span></div>
                  <div><span className="text-amber-300">Concerns: </span><span className="text-ink-muted">{match.concerns.join(' ') || 'None'}</span></div>
                  <div><span className="text-cyan-300">Suggestions: </span><span className="text-ink-muted">{match.suggestions.join(' ') || 'None'}</span></div>
                </div>
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}
import { useEffect, useState } from 'react'
import { BarChart3 } from 'lucide-react'
import { api } from '../lib/api'
import { DailyReport } from '../types/api'
import { Card, EmptyState, ErrorState, Loading, PageHeader, StatCard } from '../components/ui/Card'

export default function Reports() {
  const [report, setReport] = useState<DailyReport | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get<DailyReport>('/api/reports/daily').then(setReport).catch((err) => setError(err.message)).finally(() => setLoading(false))
  }, [])

  if (error && !report) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader title="Daily Reports" subtitle="Metrics and errors from the autonomous run." actions={<BarChart3 className="text-cyan-300" />} />
      {!report ? <EmptyState title="No report yet" hint="Run the agent to generate a report." /> : (
        <div>
          <div className="mb-4 text-sm text-ink-muted">Report date: <span className="text-white">{report.report_date}</span></div>
          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard label="Jobs discovered" value={report.metrics.jobs_discovered ?? 0} />
            <StatCard label="Jobs evaluated" value={report.metrics.jobs_evaluated ?? 0} accent="text-violet-300" />
            <StatCard label="Excellent matches" value={report.metrics.excellent_matches ?? 0} accent="text-emerald-300" />
            <StatCard label="Drafts prepared" value={report.metrics.drafts_prepared ?? 0} accent="text-cyan-300" />
            <StatCard label="Pending approvals" value={report.metrics.pending_approvals ?? 0} accent="text-amber-300" />
            <StatCard label="Applications submitted" value={report.metrics.applications_submitted ?? 0} accent="text-rose-300" />
            <StatCard label="Agent errors" value={report.metrics.agent_errors ?? 0} accent="text-rose-300" />
            <StatCard label="Runs" value={report.metrics.runs ?? 0} />
          </div>
          <Card className="mt-4">
            <h2 className="mb-3 font-semibold text-white">Errors</h2>
            {report.errors.length === 0 ? <p className="text-sm text-ink-muted">No errors recorded.</p> : (
              <div className="space-y-2">{report.errors.map((err, index) => <div key={index} className="rounded-lg border border-rose-500/20 bg-rose-500/5 p-2 font-mono text-xs text-rose-200">{JSON.stringify(err)}</div>)}</div>
            )}
          </Card>
        </div>
      )}
    </div>
  )
}
import { useEffect, useState } from 'react'
import { Download, FileText, Wand2 } from 'lucide-react'
import { api, downloadUrl } from '../lib/api'
import { Application, Job } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Field, Loading, PageHeader } from '../components/ui/Card'

export default function ResumeBuilder() {
  const [apps, setApps] = useState<Application[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [selected, setSelected] = useState('')
  const [text, setText] = useState('')
  const [draftId, setDraftId] = useState('')
  const [changes, setChanges] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.get<Application[]>('/api/applications'), api.get<Job[]>('/api/jobs?limit=200')])
      .then(([a, j]) => { setApps(a); setJobs(j); if (a[0]) setSelected(`${a[0].id}|${a[0].job_id}`) })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const jobMap = new Map(jobs.map((job) => [job.id, job]))

  async function generate() {
    if (!selected) return
    const [applicationId, jobId] = selected.split('|')
    setBusy(true)
    setError('')
    try {
      const result = await api.post<{ draft_id: string; text_content: string; changes: string[] }>('/api/resume/customize', { application_id: applicationId, job_id: jobId })
      setDraftId(result.draft_id)
      setText(result.text_content)
      setChanges(result.changes)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Generation failed')
    } finally {
      setBusy(false)
    }
  }

  if (error && !apps.length) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader title="Resume Builder" subtitle="ATS-friendly DOCX draft. Original resume stays untouched. No fabricated facts." />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {apps.length === 0 ? <EmptyState title="No applications to customize" hint="Run the agent to prepare an application first." /> : (
        <div className="grid gap-4 lg:grid-cols-3">
          <Card>
            <Field label="Application">
              <select className="input" value={selected} onChange={(e) => setSelected(e.target.value)}>
                {apps.map((app) => <option key={app.id} value={`${app.id}|${app.job_id}`}>{jobMap.get(app.job_id)?.title || app.job_id} — {jobMap.get(app.job_id)?.company || ''}</option>)}
              </select>
            </Field>
            <button className="btn-primary mt-4 w-full" disabled={busy || !selected} onClick={generate}><Wand2 size={16} /> {busy ? 'Generating…' : 'Generate tailored draft'}</button>
            {draftId && <button className="btn-ghost mt-2 w-full" onClick={() => downloadUrl(`/api/resume/drafts/${draftId}/download`, `jobpilot-resume-${draftId}.docx`)}><Download size={16} /> Download DOCX</button>}
            <div className="mt-4 space-y-2 text-xs text-ink-muted">
              <div className="font-semibold uppercase tracking-wider text-white">Changes</div>
              {changes.length ? changes.map((change) => <div key={change} className="panel-soft p-2">{change}</div>) : <div>No draft generated yet.</div>}
            </div>
          </Card>
          <Card className="lg:col-span-2">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="flex items-center gap-2 font-semibold text-white"><FileText size={18} className="text-violet-300" /> Draft preview</h2>
              {draftId && <Badge tone="bg-emerald-500/20 text-emerald-200">DOCX ready</Badge>}
            </div>
            {text ? <pre className="max-h-[560px] overflow-auto whitespace-pre-wrap rounded-xl bg-[#070b18] p-4 font-mono text-xs text-ink">{text}</pre> : <EmptyState title="No draft preview" hint="Generate a tailored resume draft." />}
          </Card>
        </div>
      )}
    </div>
  )
}
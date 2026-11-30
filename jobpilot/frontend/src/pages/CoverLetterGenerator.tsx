import { useEffect, useState } from 'react'
import { Download, Mail, RefreshCw, Wand2 } from 'lucide-react'
import { api, downloadText } from '../lib/api'
import { Application, Job } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Field, Loading, PageHeader } from '../components/ui/Card'

export default function CoverLetterGenerator() {
  const [apps, setApps] = useState<Application[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [selected, setSelected] = useState('')
  const [tone, setTone] = useState('professional')
  const [content, setContent] = useState('')
  const [mode, setMode] = useState('')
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
      const result = await api.post<{ content: string; mode: string }>('/api/cover-letter/generate', { application_id: applicationId, job_id: jobId, tone })
      setContent(result.content)
      setMode(result.mode)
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
      <PageHeader title="Cover Letter Generator" subtitle="Personalized, editable, and never fabricated." />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {apps.length === 0 ? <EmptyState title="No applications to write for" hint="Run the agent to prepare an application first." /> : (
        <div className="grid gap-4 lg:grid-cols-3">
          <Card>
            <Field label="Application">
              <select className="input" value={selected} onChange={(e) => setSelected(e.target.value)}>
                {apps.map((app) => <option key={app.id} value={`${app.id}|${app.job_id}`}>{jobMap.get(app.job_id)?.title || app.job_id} — {jobMap.get(app.job_id)?.company || ''}</option>)}
              </select>
            </Field>
            <div className="mt-3"><Field label="Tone"><select className="input" value={tone} onChange={(e) => setTone(e.target.value)}><option value="professional">Professional</option><option value="concise">Concise</option><option value="enthusiastic">Enthusiastic</option></select></Field></div>
            <button className="btn-primary mt-4 w-full" disabled={busy || !selected} onClick={generate}>{busy ? <RefreshCw size={16} className="animate-spin" /> : <Wand2 size={16} />} {busy ? 'Writing…' : content ? 'Regenerate' : 'Generate cover letter'}</button>
            {content && <button className="btn-ghost mt-2 w-full" onClick={() => downloadText('jobpilot-cover-letter.txt', content)}><Download size={16} /> Download text</button>}
            {mode && <div className="mt-3"><Badge tone={mode === 'live' ? 'bg-emerald-500/20 text-emerald-200' : 'bg-amber-500/20 text-amber-200'}>{mode} generation</Badge></div>}
          </Card>
          <Card className="lg:col-span-2">
            <div className="mb-3 flex items-center gap-2"><Mail size={18} className="text-cyan-300" /><h2 className="font-semibold text-white">Preview and edit</h2></div>
            {content ? <textarea className="input min-h-[520px] font-mono text-xs" value={content} onChange={(e) => setContent(e.target.value)} /> : <EmptyState title="No cover letter yet" hint="Generate a draft from the candidate profile and job description." />}
          </Card>
        </div>
      )}
    </div>
  )
}
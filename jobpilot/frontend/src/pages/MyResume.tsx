import { useEffect, useRef, useState } from 'react'
import { FileText, Trash2, Upload } from 'lucide-react'
import { api } from '../lib/api'
import { Resume } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { formatDate } from '../lib/format'

export default function MyResume() {
  const [resume, setResume] = useState<Resume | null>(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  async function load() {
    setLoading(true)
    setError('')
    try {
      setResume(await api.get<Resume>('/api/resume'))
    } catch (err) {
      if (err instanceof Error && err.message.includes('404')) setResume(null)
      else setError(err instanceof Error ? err.message : 'Failed to load resume')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  async function upload(file: File) {
    setBusy(true)
    setError('')
    try {
      setResume(await api.upload<Resume>('/api/resume/upload', file))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setBusy(false)
    }
  }

  async function remove() {
    setBusy(true)
    try {
      await api.delete('/api/resume')
      setResume(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Delete failed')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div>
      <PageHeader
        title="My Resume"
        subtitle="PDF and DOCX extraction. The original file is never modified."
        actions={<button className="btn-primary" disabled={busy} onClick={() => inputRef.current?.click()}><Upload size={16} /> {busy ? 'Working…' : 'Upload resume'}</button>}
      />
      <input ref={inputRef} type="file" accept=".pdf,.docx" className="hidden" onChange={(event) => { const file = event.target.files?.[0]; if (file) upload(file); event.target.value = '' }} />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {loading ? <Loading /> : !resume ? (
        <EmptyState title="No resume uploaded" hint="Upload a PDF or DOCX to generate a candidate profile." />
      ) : (
        <div className="grid gap-4 lg:grid-cols-3">
          <Card>
            <div className="flex items-center gap-3">
              <div className="rounded-xl bg-electric/20 p-3 text-electric"><FileText size={22} /></div>
              <div className="min-w-0">
                <div className="truncate font-semibold text-white">{resume.filename}</div>
                <div className="text-xs text-ink-muted">{resume.mime}</div>
              </div>
            </div>
            <div className="mt-4 space-y-2 text-sm">
              <div className="flex justify-between"><span className="text-ink-muted">Uploaded</span><span>{formatDate(resume.uploaded_at)}</span></div>
              <div className="flex justify-between"><span className="text-ink-muted">Characters</span><span>{resume.extracted_text.length}</span></div>
              <div className="flex justify-between"><span className="text-ink-muted">Status</span><Badge tone="bg-emerald-500/20 text-emerald-200">Extracted</Badge></div>
            </div>
            <button className="btn-danger mt-5 w-full" disabled={busy} onClick={remove}><Trash2 size={16} /> Delete resume</button>
          </Card>
          <Card className="lg:col-span-2">
            <h2 className="mb-3 font-semibold text-white">Extracted text</h2>
            <pre className="max-h-[520px] overflow-auto whitespace-pre-wrap rounded-xl bg-[#070b18] p-4 font-mono text-xs text-ink-muted">{resume.extracted_text || 'No text extracted.'}</pre>
          </Card>
        </div>
      )}
    </div>
  )
}
import { useEffect, useState } from 'react'
import { Save, Settings2 } from 'lucide-react'
import { api } from '../lib/api'
import { AgentStatus, Preferences, Profile } from '../types/api'
import { Badge, Card, ErrorState, Field, Loading, PageHeader } from '../components/ui/Card'

export default function Settings() {
  const [prefs, setPrefs] = useState<Preferences | null>(null)
  const [profile, setProfile] = useState<Profile | null>(null)
  const [status, setStatus] = useState<AgentStatus | null>(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    Promise.all([api.get<Preferences>('/api/preferences'), api.get<Profile>('/api/profile'), api.get<AgentStatus>('/api/agent/status')])
      .then(([p, pr, s]) => { setPrefs(p); setProfile(pr); setStatus(s) })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  async function save() {
    if (!prefs) return
    setBusy(true)
    setError('')
    setSaved(false)
    try {
      setPrefs(await api.put<Preferences>('/api/preferences', prefs))
      setSaved(true)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Save failed')
    } finally {
      setBusy(false)
    }
  }

  if (error && !prefs) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader title="Settings" subtitle="Preferences, schedule, source health, and AI mode." actions={<button className="btn-primary" disabled={busy} onClick={save}><Save size={16} /> {busy ? 'Saving…' : saved ? 'Saved' : 'Save preferences'}</button>} />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {prefs && (
        <div className="grid gap-4 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <h2 className="mb-4 flex items-center gap-2 font-semibold text-white"><Settings2 size={18} className="text-electric" /> Job preferences</h2>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Roles (comma separated)"><input className="input" value={prefs.roles.join(', ')} onChange={(e) => setPrefs({ ...prefs, roles: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} /></Field>
              <Field label="Locations (comma separated)"><input className="input" value={prefs.locations.join(', ')} onChange={(e) => setPrefs({ ...prefs, locations: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} /></Field>
              <Field label="Work arrangements"><input className="input" value={prefs.work_arrangements.join(', ')} onChange={(e) => setPrefs({ ...prefs, work_arrangements: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} /></Field>
              <Field label="Keywords"><input className="input" value={prefs.keywords.join(', ')} onChange={(e) => setPrefs({ ...prefs, keywords: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} /></Field>
              <Field label="Minimum salary"><input className="input" type="number" value={prefs.min_salary ?? ''} onChange={(e) => setPrefs({ ...prefs, min_salary: e.target.value ? Number(e.target.value) : null })} /></Field>
              <Field label="Maximum salary"><input className="input" type="number" value={prefs.max_salary ?? ''} onChange={(e) => setPrefs({ ...prefs, max_salary: e.target.value ? Number(e.target.value) : null })} /></Field>
              <Field label="Score threshold"><input className="input" type="number" value={prefs.score_threshold} onChange={(e) => setPrefs({ ...prefs, score_threshold: Number(e.target.value) })} /></Field>
              <Field label="Max jobs per run"><input className="input" type="number" value={prefs.max_jobs_per_run} onChange={(e) => setPrefs({ ...prefs, max_jobs_per_run: Number(e.target.value) })} /></Field>
              <Field label="Schedule cron"><input className="input font-mono" value={prefs.schedule_cron} onChange={(e) => setPrefs({ ...prefs, schedule_cron: e.target.value })} /></Field>
              <Field label="Exclude keywords"><input className="input" value={prefs.exclude_keywords.join(', ')} onChange={(e) => setPrefs({ ...prefs, exclude_keywords: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} /></Field>
            </div>
          </Card>
          <div className="space-y-4">
            <Card>
              <h2 className="mb-3 font-semibold text-white">Runtime</h2>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between"><span className="text-ink-muted">Demo mode</span><Badge tone={status?.demo_mode ? 'bg-amber-500/20 text-amber-200' : 'bg-emerald-500/20 text-emerald-200'}>{status?.demo_mode ? 'on' : 'off'}</Badge></div>
                <div className="flex justify-between"><span className="text-ink-muted">AI mode</span><span className="text-white">{status?.ai_mode || '—'}</span></div>
                <div className="flex justify-between"><span className="text-ink-muted">Scheduler</span><span className="text-white">{status?.scheduler_enabled ? 'enabled' : 'disabled'}</span></div>
                <div className="flex justify-between"><span className="text-ink-muted">Connected sources</span><span className="text-white">{status?.connected_sources ?? 0}</span></div>
              </div>
            </Card>
            <Card>
              <h2 className="mb-3 font-semibold text-white">Profile</h2>
              {profile && <div className="space-y-1 text-sm"><div className="font-semibold text-white">{profile.full_name}</div><div className="text-ink-muted">{profile.email}</div><div className="text-ink-muted">{profile.skills.length} skills</div></div>}
              <div className="mt-3 text-xs text-ink-muted">Edit profile details on the Candidate Profile page.</div>
            </Card>
            <Card>
              <h2 className="mb-3 font-semibold text-white">Source health</h2>
              {status?.source_health.map((source) => (
                <div key={source.name} className="mb-2 flex items-center justify-between text-sm"><span className="text-white">{source.name}</span><Badge tone={source.health === 'unavailable' ? 'bg-rose-500/20 text-rose-200' : source.health === 'disabled' ? 'bg-slate-500/20 text-slate-300' : 'bg-emerald-500/20 text-emerald-200'}>{source.health}</Badge></div>
              ))}
            </Card>
          </div>
        </div>
      )}
    </div>
  )
}
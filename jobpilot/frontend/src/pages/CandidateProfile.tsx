import { useEffect, useState } from 'react'
import { Save, UserRound } from 'lucide-react'
import { api } from '../lib/api'
import { Profile } from '../types/api'
import { Badge, Card, ErrorState, Field, Loading, PageHeader } from '../components/ui/Card'

export default function CandidateProfile() {
  const [profile, setProfile] = useState<Profile | null>(null)
  const [skills, setSkills] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    api.get<Profile>('/api/profile').then((data) => { setProfile(data); setSkills((data.skills || []).join(', ')) }).catch((err) => setError(err.message))
  }, [])

  async function save() {
    if (!profile) return
    setBusy(true)
    setError('')
    setSaved(false)
    try {
      const data = await api.put<Profile>('/api/profile', {
        full_name: profile.full_name,
        email: profile.email,
        phone: profile.phone,
        location: profile.location,
        summary: profile.summary,
        experience_years: profile.experience_years,
        skills: skills.split(',').map((s) => s.trim()).filter(Boolean),
      })
      setProfile(data)
      setSaved(true)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Save failed')
    } finally {
      setBusy(false)
    }
  }

  if (error && !profile) return <ErrorState message={error} />
  if (!profile) return <Loading />

  return (
    <div>
      <PageHeader
        title="Candidate Profile"
        subtitle="Generated from the resume and editable before matching."
        actions={<button className="btn-primary" disabled={busy} onClick={save}><Save size={16} /> {busy ? 'Saving…' : saved ? 'Saved' : 'Save changes'}</button>}
      />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <div className="mb-4 flex items-center gap-2"><UserRound className="text-electric" /><h2 className="font-semibold text-white">Personal details</h2></div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Full name"><input className="input" value={profile.full_name} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} /></Field>
            <Field label="Email"><input className="input" value={profile.email} onChange={(e) => setProfile({ ...profile, email: e.target.value })} /></Field>
            <Field label="Phone"><input className="input" value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} /></Field>
            <Field label="Location"><input className="input" value={profile.location} onChange={(e) => setProfile({ ...profile, location: e.target.value })} /></Field>
            <Field label="Experience years"><input className="input" type="number" value={profile.experience_years} onChange={(e) => setProfile({ ...profile, experience_years: Number(e.target.value) })} /></Field>
            <Field label="Skills (comma separated)"><input className="input" value={skills} onChange={(e) => setSkills(e.target.value)} /></Field>
          </div>
          <div className="mt-4"><Field label="Summary"><textarea className="input min-h-[110px]" value={profile.summary} onChange={(e) => setProfile({ ...profile, summary: e.target.value })} /></Field></div>
        </Card>
        <div className="space-y-4">
          <Card>
            <h2 className="mb-3 font-semibold text-white">Education</h2>
            {profile.education.length === 0 ? <p className="text-sm text-ink-muted">No education detected.</p> : profile.education.map((item, index) => (
              <div key={index} className="panel-soft mb-2 p-3 text-sm"><div className="font-semibold text-white">{String(item.degree || '')}</div><div className="text-xs text-ink-muted">{String(item.school || '')} · {String(item.year || '')}</div></div>
            ))}
          </Card>
          <Card>
            <h2 className="mb-3 font-semibold text-white">Projects</h2>
            {profile.projects.length === 0 ? <p className="text-sm text-ink-muted">No projects detected.</p> : profile.projects.map((item, index) => (
              <div key={index} className="panel-soft mb-2 p-3 text-sm"><div className="font-semibold text-white">{String(item.name || '')}</div><div className="text-xs text-ink-muted">{String(item.description || '')}</div></div>
            ))}
          </Card>
          <Card>
            <h2 className="mb-3 font-semibold text-white">Data quality</h2>
            {profile.missing_fields.length === 0 ? <Badge tone="bg-emerald-500/20 text-emerald-200">Complete</Badge> : (
              <div className="flex flex-wrap gap-2">{profile.missing_fields.map((field) => <Badge key={field} tone="bg-amber-500/20 text-amber-200">Missing {field}</Badge>)}</div>
            )}
          </Card>
        </div>
      </div>
    </div>
  )
}
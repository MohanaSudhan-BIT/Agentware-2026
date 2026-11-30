import { useEffect, useState } from 'react'
import { Bot, Pause, Play, Power, RotateCcw, Square, TriangleAlert } from 'lucide-react'
import { api } from '../lib/api'
import { AgentLog, AgentRun, AgentStatus } from '../types/api'
import { Badge, Card, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { formatDate, statusColor } from '../lib/format'
import { EmergencyButton } from '../components/agent/EmergencyButton'
import { Modal } from '../components/ui/Modal'

export default function AgentControlCenter() {
  const [status, setStatus] = useState<AgentStatus | null>(null)
  const [logs, setLogs] = useState<AgentLog[]>([])
  const [runs, setRuns] = useState<AgentRun[]>([])
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const [resetOpen, setResetOpen] = useState(false)
  const [resetReason, setResetReason] = useState('Explicit restart after review')

  async function load() {
    try {
      const [s, l, r] = await Promise.all([
        api.get<AgentStatus>('/api/agent/status'),
        api.get<AgentLog[]>('/api/agent/logs?limit=20'),
        api.get<AgentRun[]>('/api/agent/history?limit=10'),
      ])
      setStatus(s)
      setLogs(l)
      setRuns(r)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load agent state')
    }
  }

  useEffect(() => {
    load()
    const timer = window.setInterval(load, 5000)
    return () => window.clearInterval(timer)
  }, [])

  async function action(path: string, label: string) {
    setBusy(label)
    setError('')
    try {
      await api.post(path)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : `${label} failed`)
    } finally {
      setBusy('')
    }
  }

  async function reset() {
    setBusy('reset')
    setError('')
    try {
      await api.post('/api/agent/reset-emergency-stop', { reason: resetReason, actor: 'dashboard' })
      setResetOpen(false)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Reset failed')
    } finally {
      setBusy('')
    }
  }

  if (error && !status) return <ErrorState message={error} />
  if (!status) return <Loading />

  return (
    <div>
      <PageHeader
        title="Agent Control Center"
        subtitle="Backend-enforced state. The kill switch is not decorative."
        actions={<Badge tone={statusColor(status.status)}>{status.status.replace('_', ' ')}</Badge>}
      />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      {status.emergency_stop && (
        <div className="mb-4 rounded-xl border border-rose-500/40 bg-rose-500/10 p-4">
          <div className="flex items-center gap-2 font-semibold text-rose-200"><TriangleAlert size={18} /> Emergency stop active</div>
          <div className="mt-1 text-sm text-rose-100/80">{status.emergency_reason} · {status.emergency_actor} · {formatDate(status.emergency_triggered_at)}</div>
          <button className="btn-warn mt-3" disabled={busy === 'reset'} onClick={() => setResetOpen(true)}><RotateCcw size={16} /> Reset with explicit authorization</button>
        </div>
      )}
      <div className="grid gap-4 xl:grid-cols-3">
        <Card className="xl:col-span-2">
          <h2 className="mb-4 flex items-center gap-2 font-semibold text-white"><Bot className="text-electric" /> Execution</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="panel-soft p-3"><div className="text-xs uppercase tracking-wider text-ink-muted">Current stage</div><div className="mt-1 font-semibold text-white">{status.current_node || '—'}</div></div>
            <div className="panel-soft p-3"><div className="text-xs uppercase tracking-wider text-ink-muted">Last run</div><div className="mt-1 font-semibold text-white">{formatDate(status.last_run_at)}</div></div>
            <div className="panel-soft p-3"><div className="text-xs uppercase tracking-wider text-ink-muted">Next scheduled</div><div className="mt-1 font-semibold text-white">{formatDate(status.next_run_at)}</div></div>
            <div className="panel-soft p-3"><div className="text-xs uppercase tracking-wider text-ink-muted">Scheduler</div><div className="mt-1 font-semibold text-white">{status.scheduler_enabled ? 'Enabled' : 'Disabled'}</div></div>
          </div>
          <div className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
            <button className="btn-primary" disabled={!!busy || status.emergency_stop || status.status === 'running'} onClick={() => action('/api/agent/start', 'start')}><Play size={16} /> {busy === 'start' ? 'Starting…' : 'Start'}</button>
            <button className="btn-warn" disabled={!!busy || status.status !== 'running'} onClick={() => action('/api/agent/pause', 'pause')}><Pause size={16} /> Pause</button>
            <button className="btn-ghost" disabled={!!busy || status.emergency_stop} onClick={() => action('/api/agent/resume', 'resume')}><Play size={16} /> Resume</button>
            <button className="btn-ghost" disabled={!!busy || status.status !== 'running'} onClick={() => action('/api/agent/stop', 'stop')}><Square size={16} /> Stop</button>
          </div>
          <div className="mt-4"><EmergencyButton /></div>
          <div className="mt-3 flex items-center gap-2 text-xs text-ink-muted"><Power size={14} /> Emergency stop blocks new runs and sensitive actions immediately.</div>
        </Card>
        <div className="space-y-4">
          <Card>
            <h2 className="mb-3 font-semibold text-white">Source health</h2>
            <div className="space-y-2">
              {status.source_health.map((source) => (
                <div key={source.name} className="panel-soft flex items-center justify-between p-2 text-sm">
                  <div><div className="font-semibold text-white">{source.name}</div><div className="text-[10px] uppercase tracking-wider text-ink-muted">{source.mode}</div></div>
                  <Badge tone={source.health === 'unavailable' ? 'bg-rose-500/20 text-rose-200' : source.health === 'disabled' ? 'bg-slate-500/20 text-slate-300' : 'bg-emerald-500/20 text-emerald-200'}>{source.health}</Badge>
                </div>
              ))}
            </div>
          </Card>
          <Card>
            <h2 className="mb-3 font-semibold text-white">Recent errors</h2>
            {logs.filter((log) => !log.success).length === 0 ? <p className="text-sm text-ink-muted">No errors recorded.</p> : logs.filter((log) => !log.success).slice(0, 5).map((log) => (
              <div key={log.id} className="mb-2 rounded-lg border border-rose-500/20 bg-rose-500/5 p-2 text-xs text-rose-200">{log.agent}: {log.error || log.action}</div>
            ))}
          </Card>
        </div>
      </div>
      <div className="mt-4 grid gap-4 xl:grid-cols-2">
        <Card>
          <h2 className="mb-3 font-semibold text-white">Live execution logs</h2>
          <div className="max-h-80 space-y-2 overflow-auto">
            {logs.map((log) => (
              <div key={log.id} className="panel-soft p-2 font-mono text-xs">
                <div className="flex justify-between text-ink-muted"><span>{log.agent}</span><span>{formatDate(log.timestamp)}</span></div>
                <div className="text-white">{log.action}</div>
                <div className="line-clamp-2 text-ink-muted">{log.result_summary || log.error}</div>
              </div>
            ))}
          </div>
        </Card>
        <Card>
          <h2 className="mb-3 font-semibold text-white">Run history</h2>
          <div className="space-y-2">
            {runs.map((run) => (
              <div key={run.id} className="panel-soft flex items-center justify-between p-2 text-sm">
                <div><div className="font-mono text-xs text-ink-muted">{run.id.slice(0, 8)}</div><div className="text-white">{run.trigger} · {run.jobs_discovered} jobs</div></div>
                <Badge tone={statusColor(run.status)}>{run.status}</Badge>
              </div>
            ))}
          </div>
        </Card>
      </div>
      <Modal
        open={resetOpen}
        title="Reset emergency stop?"
        onClose={() => setResetOpen(false)}
        footer={<><button className="btn-ghost" onClick={() => setResetOpen(false)}>Cancel</button><button className="btn-warn" disabled={busy === 'reset' || !resetReason.trim()} onClick={reset}>Reset and unlock Start</button></>}
      >
        <p className="mb-3">Resetting clears the stop flag but does not start the agent. Start requires a separate explicit action.</p>
        <textarea className="input min-h-[80px]" value={resetReason} onChange={(e) => setResetReason(e.target.value)} />
      </Modal>
    </div>
  )
}
import { useEffect, useState } from 'react'
import { Download, ScrollText } from 'lucide-react'
import { api, downloadJson } from '../lib/api'
import { AgentLog, AgentRun } from '../types/api'
import { Badge, Card, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui/Card'
import { formatDate, statusColor } from '../lib/format'
import { connectAgentSocket } from '../lib/ws'

export default function AgentActivityLogs() {
  const [runs, setRuns] = useState<AgentRun[]>([])
  const [logs, setLogs] = useState<AgentLog[]>([])
  const [selected, setSelected] = useState('')
  const [trace, setTrace] = useState<unknown>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function load() {
    try {
      const [r, l] = await Promise.all([api.get<AgentRun[]>('/api/agent/history?limit=50'), api.get<AgentLog[]>('/api/agent/logs?limit=200')])
      setRuns(r)
      setLogs(l)
      if (!selected && r[0]) setSelected(r[0].id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load logs')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    const socket = connectAgentSocket(() => load(), () => undefined)
    const timer = window.setInterval(load, 10000)
    return () => { socket.close(); window.clearInterval(timer) }
  }, [])

  async function loadTrace() {
    if (!selected) return
    try {
      setTrace(await api.get(`/api/agent/runs/${selected}/trace`))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load trace')
    }
  }

  const filtered = selected ? logs.filter((log) => log.run_id === selected) : logs

  if (error && !logs.length) return <ErrorState message={error} />
  if (loading) return <Loading />

  return (
    <div>
      <PageHeader
        title="Agent Activity Logs"
        subtitle="Append-only execution trace, tool calls, decisions, and errors."
        actions={<button className="btn-ghost" disabled={!selected} onClick={loadTrace}><ScrollText size={16} /> Load full trace</button>}
      />
      {error && <div className="mb-4"><ErrorState message={error} /></div>}
      <div className="grid gap-4 xl:grid-cols-3">
        <Card>
          <h2 className="mb-3 font-semibold text-white">Runs</h2>
          {runs.length === 0 ? <EmptyState title="No runs" hint="Start the agent to create a trace." /> : (
            <div className="space-y-2">
              {runs.map((run) => (
                <button key={run.id} className={`w-full rounded-xl border p-2 text-left text-sm ${selected === run.id ? 'border-electric/50 bg-electric/10' : 'border-white/10 bg-white/[0.02]'}`} onClick={() => { setSelected(run.id); setTrace(null) }}>
                  <div className="flex items-center justify-between"><span className="font-mono text-xs text-ink-muted">{run.id.slice(0, 8)}</span><Badge tone={statusColor(run.status)}>{run.status}</Badge></div>
                  <div className="mt-1 text-white">{run.trigger} · {run.jobs_discovered} discovered</div>
                  <div className="text-xs text-ink-muted">{formatDate(run.started_at)}</div>
                </button>
              ))}
            </div>
          )}
        </Card>
        <div className="space-y-4 xl:col-span-2">
          <Card>
            <div className="mb-3 flex items-center justify-between">
              <h2 className="font-semibold text-white">Execution timeline</h2>
              <button className="btn-ghost px-2 py-1 text-xs" disabled={!trace} onClick={() => downloadJson(`jobpilot-trace-${selected || 'run'}.json`, trace)}><Download size={14} /> Export JSON</button>
            </div>
            {filtered.length === 0 ? <EmptyState title="No log entries" hint="Run the agent to generate entries." /> : (
              <div className="max-h-[520px] space-y-2 overflow-auto">
                {filtered.map((log) => (
                  <div key={log.id} className="panel-soft p-3 font-mono text-xs">
                    <div className="flex flex-wrap items-center justify-between gap-2 text-ink-muted"><span>{formatDate(log.timestamp)}</span><span>{log.agent} · {log.duration_ms}ms</span><Badge tone={log.success ? 'bg-emerald-500/20 text-emerald-200' : 'bg-rose-500/20 text-rose-200'}>{log.success ? 'ok' : 'error'}</Badge></div>
                    <div className="mt-1 text-sm text-white">{log.action}</div>
                    {log.tool_name && <div className="text-cyan-300">tool: {log.tool_name}</div>}
                    {log.decision && <div className="text-ink-muted">decision: {log.decision}</div>}
                    <div className="text-ink-muted">{log.result_summary || log.error}</div>
                    {log.input_summary && <details className="mt-1 text-ink-muted"><summary className="cursor-pointer">input</summary><div className="whitespace-pre-wrap">{log.input_summary}</div></details>}
                  </div>
                ))}
              </div>
            )}
          </Card>
          {trace !== null && (
            <Card>
              <h2 className="mb-3 font-semibold text-white">Full trace preview</h2>
              <pre className="max-h-72 overflow-auto rounded-xl bg-[#070b18] p-3 font-mono text-[10px] text-ink-muted">{JSON.stringify(trace, null, 2)}</pre>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
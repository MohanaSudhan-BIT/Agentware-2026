export function formatDate(value: string | null | undefined) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString()
}

export function scoreColor(score: number) {
  if (score >= 85) return 'text-emerald-400'
  if (score >= 70) return 'text-cyan-300'
  if (score >= 55) return 'text-amber-300'
  return 'text-rose-300'
}

export function statusColor(status: string) {
  const colors: Record<string, string> = {
    idle: 'bg-slate-500/20 text-slate-300',
    running: 'bg-cyan-500/20 text-cyan-200',
    paused: 'bg-amber-500/20 text-amber-200',
    stopping: 'bg-orange-500/20 text-orange-200',
    emergency_stopped: 'bg-rose-500/20 text-rose-200',
    failed: 'bg-rose-500/20 text-rose-200',
    completed: 'bg-emerald-500/20 text-emerald-200',
    pending: 'bg-amber-500/20 text-amber-200',
    approved: 'bg-emerald-500/20 text-emerald-200',
    rejected: 'bg-rose-500/20 text-rose-200',
    submitted: 'bg-cyan-500/20 text-cyan-200',
    shortlisted: 'bg-violet-500/20 text-violet-200',
    discovered: 'bg-slate-500/20 text-slate-300',
    suspicious: 'bg-rose-500/20 text-rose-200',
    duplicate: 'bg-slate-500/20 text-slate-300',
  }
  return colors[status] || 'bg-slate-500/20 text-slate-300'
}
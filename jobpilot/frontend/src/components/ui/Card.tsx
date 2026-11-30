import { ReactNode } from 'react'
import { Loader2, Sparkles } from 'lucide-react'

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`panel p-5 ${className}`}>{children}</div>
}

export function PageHeader({ title, subtitle, actions }: { title: string; subtitle?: string; actions?: ReactNode }) {
  return (
    <div className="mb-6 flex flex-wrap items-end justify-between gap-3 animate-fade-up">
      <div>
        <h1 className="bg-gradient-to-r from-white via-white to-slate-300 bg-clip-text text-2xl font-bold tracking-tight text-transparent">
          {title}
        </h1>
        {subtitle && <p className="mt-1 text-sm text-ink-muted">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
    </div>
  )
}

export function StatCard({ label, value, hint, accent = 'text-cyan-300' }: { label: string; value: ReactNode; hint?: string; accent?: string }) {
  return (
    <div className="panel-interactive group relative overflow-hidden p-4">
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-electric/50 to-transparent opacity-0 transition-opacity duration-300 group-hover:opacity-100" />
      <div className="text-xs font-semibold uppercase tracking-wider text-ink-muted">{label}</div>
      <div className={`mt-2 text-3xl font-bold tabular-nums transition-transform duration-300 group-hover:scale-[1.03] origin-left ${accent}`}>
        {value}
      </div>
      {hint && <div className="mt-1 text-xs text-ink-muted">{hint}</div>}
    </div>
  )
}

export function Badge({ children, tone = 'bg-slate-500/20 text-slate-300' }: { children: ReactNode; tone?: string }) {
  return <span className={`badge ${tone}`}>{children}</span>
}

export function EmptyState({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="panel-soft flex flex-col items-center justify-center p-10 text-center animate-fade-in">
      <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-2xl border border-white/10 bg-white/5 text-electric shadow-glow">
        <Sparkles size={20} />
      </div>
      <div className="text-lg font-semibold text-white">{title}</div>
      {hint && <div className="mt-1 max-w-md text-sm text-ink-muted">{hint}</div>}
    </div>
  )
}

export function Loading({ label = 'Loading live backend data…' }: { label?: string }) {
  return (
    <div className="space-y-4 animate-fade-in">
      <div className="panel-soft flex flex-col items-center justify-center gap-3 p-8 text-center">
        <div className="relative flex h-10 w-10 items-center justify-center">
          <span className="absolute inset-0 rounded-full bg-electric/25 animate-ping" />
          <Loader2 size={22} className="animate-spin text-electric" />
        </div>
        <div className="text-sm font-medium text-ink-muted">{label}</div>
      </div>
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="skeleton-shimmer h-24" />
        <div className="skeleton-shimmer h-24" />
        <div className="skeleton-shimmer h-24" />
      </div>
    </div>
  )
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="animate-fade-up rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-200 shadow-[0_0_24px_rgba(244,63,94,0.12)]">
      {message}
    </div>
  )
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="label">{label}</span>
      {children}
    </label>
  )
}

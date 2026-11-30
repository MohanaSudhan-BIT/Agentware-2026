import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import {
  Activity, BarChart3, Bot, BriefcaseBusiness, CheckSquare, FileText, Home, LayoutDashboard,
  Mail, Menu, Settings, ShieldAlert, Sparkles, UserRound, Wifi, WifiOff, X,
} from 'lucide-react'
import { api } from '../../lib/api'
import { connectAgentSocket } from '../../lib/ws'
import { AgentStatus } from '../../types/api'
import { statusColor } from '../../lib/format'
import { EmergencyButton } from '../agent/EmergencyButton'

const links = [
  { to: '/', label: 'Overview', icon: Home },
  { to: '/resume', label: 'My Resume', icon: FileText },
  { to: '/profile', label: 'Candidate Profile', icon: UserRound },
  { to: '/jobs', label: 'Job Discovery', icon: BriefcaseBusiness },
  { to: '/matches', label: 'AI Job Matches', icon: Sparkles },
  { to: '/saved', label: 'Saved Jobs', icon: CheckSquare },
  { to: '/applications', label: 'Application Tracker', icon: BarChart3 },
  { to: '/resume-builder', label: 'Resume Builder', icon: FileText },
  { to: '/cover-letter', label: 'Cover Letter', icon: Mail },
  { to: '/agent', label: 'Agent Control', icon: Bot },
  { to: '/logs', label: 'Activity Logs', icon: Activity },
  { to: '/approvals', label: 'Approval Queue', icon: ShieldAlert },
  { to: '/reports', label: 'Reports', icon: BarChart3 },
  { to: '/settings', label: 'Settings', icon: Settings },
]

export function AppShell() {
  const [status, setStatus] = useState<AgentStatus | null>(null)
  const [connected, setConnected] = useState(false)
  const [error, setError] = useState('')
  const [mobileNavOpen, setMobileNavOpen] = useState(false)
  const [indicator, setIndicator] = useState<{ top: number; height: number; visible: boolean }>({
    top: 0,
    height: 36,
    visible: false,
  })
  const navItemRefs = useRef<Record<string, HTMLAnchorElement | null>>({})
  const location = useLocation()

  useEffect(() => {
    api.get<AgentStatus>('/api/agent/status').then(setStatus).catch((err) => setError(err.message))
    const socket = connectAgentSocket((data) => {
      const message = data as { type?: string; data?: AgentStatus }
      if (message.type === 'status' && message.data) setStatus(message.data)
    }, setConnected)
    return () => socket.close()
  }, [])

  useEffect(() => {
    setMobileNavOpen(false)
  }, [location.pathname])

  useLayoutEffect(() => {
    const activeLink = links.find((l) =>
      l.to === '/' ? location.pathname === '/' : location.pathname.startsWith(l.to),
    )
    const el = activeLink ? navItemRefs.current[activeLink.to] : null
    if (el) {
      setIndicator({
        top: el.offsetTop,
        height: el.offsetHeight,
        visible: true,
      })
    } else {
      setIndicator((prev) => ({ ...prev, visible: false }))
    }
  }, [location.pathname])

  const state = status?.status || 'idle'
  const isAgentActive = !['idle', 'stopped', 'paused', 'error'].includes(state)

  return (
    <div className="relative min-h-screen overflow-x-hidden">
      {/* Top route transition progress sweep */}
      <div
        key={`bar-${location.pathname}`}
        className="pointer-events-none fixed inset-x-0 top-0 z-50 h-0.5 origin-left bg-gradient-to-r from-electric via-cyan to-violet animate-route-bar"
      />

      {/* Ambient animated backdrop */}
      <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
        <div className="bg-grid-subtle absolute inset-0 opacity-60" />
        <div className="animate-float-slow absolute -left-24 -top-24 h-96 w-96 rounded-full bg-electric/15 blur-3xl" />
        <div
          className="animate-float-slow absolute -right-24 top-1/4 h-80 w-80 rounded-full bg-violet/15 blur-3xl"
          style={{ animationDelay: '-5s' }}
        />
        <div
          className="animate-float-slow absolute bottom-0 left-1/3 h-72 w-72 rounded-full bg-cyan/10 blur-3xl"
          style={{ animationDelay: '-9s' }}
        />
      </div>

      {status?.demo_mode && (
        <div className="animate-slide-down border-b border-amber-400/30 bg-amber-400/10 px-4 py-2 text-center text-xs font-bold uppercase tracking-[0.2em] text-amber-200 backdrop-blur-sm">
          Demo mode — fictional listings, no external submissions
        </div>
      )}

      <div className="mx-auto flex max-w-[1600px] gap-4 p-4">
        <aside className="hidden w-60 shrink-0 lg:block animate-slide-in-left">
          <div className="panel sticky top-4 p-4">
            <div className="mb-5 flex items-center gap-2.5">
              <div className="relative flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-electric/30 to-violet/30 text-electric shadow-glow ring-1 ring-white/10">
                <LayoutDashboard size={19} />
              </div>
              <div>
                <div className="font-bold tracking-tight text-white">JobPilot AI</div>
                <div className="text-[10px] uppercase tracking-widest text-ink-muted">Autonomous career agent</div>
              </div>
            </div>
            <nav className="stagger-nav relative space-y-1">
              {/* Sliding active nav pill */}
              <div
                aria-hidden="true"
                className="pointer-events-none absolute left-0 right-0 rounded-xl bg-gradient-to-r from-electric/25 via-electric/15 to-electric/5 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] transition-all duration-300 ease-[cubic-bezier(0.22,1,0.36,1)]"
                style={{
                  transform: `translateY(${indicator.top}px)`,
                  height: `${indicator.height}px`,
                  opacity: indicator.visible ? 1 : 0,
                }}
              >
                <span className="absolute left-0 top-1/2 h-5 w-1 -translate-y-1/2 rounded-r-full bg-electric shadow-[0_0_14px_rgba(47,107,255,0.95)]" />
              </div>

              {links.map(({ to, label, icon: Icon }) => (
                <NavLink
                  key={to}
                  to={to}
                  end={to === '/'}
                  ref={(el) => {
                    navItemRefs.current[to] = el
                  }}
                  className={({ isActive }) =>
                    `group relative z-10 flex items-center gap-2.5 rounded-xl px-3 py-2 text-sm transition-all duration-200 active:scale-[0.97] ${
                      isActive
                        ? 'font-medium text-white'
                        : 'text-ink-muted hover:bg-white/[0.04] hover:text-white'
                    }`
                  }
                >
                  {({ isActive }) => (
                    <>
                      <Icon
                        size={16}
                        className={`transition-all duration-200 group-hover:scale-110 ${
                          isActive ? 'text-electric drop-shadow-[0_0_8px_rgba(47,107,255,0.65)]' : ''
                        }`}
                      />
                      <span className="transition-transform duration-200 group-hover:translate-x-0.5">{label}</span>
                    </>
                  )}
                </NavLink>
              ))}
            </nav>
            <div className="mt-5 border-t border-white/10 pt-4">
              <EmergencyButton />
            </div>
          </div>
        </aside>

        <main className="min-w-0 flex-1">
          <div className="panel animate-slide-down mb-4 flex flex-wrap items-center justify-between gap-3 p-3">
            <div className="flex items-center gap-2 text-sm">
              <button
                type="button"
                className="btn-ghost px-2.5 py-1.5 lg:hidden"
                onClick={() => setMobileNavOpen((prev) => !prev)}
                aria-label="Toggle navigation"
              >
                {mobileNavOpen ? <X size={16} /> : <Menu size={16} />}
              </button>
              <span className={`badge ${statusColor(state)}`}>
                {isAgentActive && (
                  <span className="relative flex h-2 w-2">
                    <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-current opacity-75" />
                    <span className="relative inline-flex h-2 w-2 rounded-full bg-current" />
                  </span>
                )}
                {state.replace('_', ' ')}
              </span>
              <span className="text-ink-muted">Stage: <span className="text-ink">{status?.current_node || '—'}</span></span>
              {status?.emergency_stop && (
                <span className="badge animate-pulse bg-rose-500/20 text-rose-200">Emergency stop active</span>
              )}
            </div>
            <div className="flex items-center gap-3 text-xs text-ink-muted">
              <span className="flex items-center gap-1.5">
                {connected ? (
                  <>
                    <span className="relative flex h-2 w-2">
                      <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
                      <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-400" />
                    </span>
                    <Wifi size={14} className="text-emerald-400" />
                  </>
                ) : (
                  <WifiOff size={14} className="text-rose-400" />
                )}
                {connected ? 'Live' : 'Reconnecting'}
              </span>
              <span>AI: <span className="text-ink">{status?.ai_mode || '—'}</span></span>
              <span>Sources: <span className="text-ink">{status?.connected_sources ?? 0}</span></span>
              <div className="lg:hidden"><EmergencyButton compact /></div>
            </div>
          </div>

          {mobileNavOpen && (
            <div className="panel mb-4 grid grid-cols-2 gap-1.5 p-3 sm:grid-cols-3 lg:hidden animate-scale-in">
              {links.map(({ to, label, icon: Icon }) => (
                <NavLink
                  key={to}
                  to={to}
                  end={to === '/'}
                  className={({ isActive }) =>
                    `flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-medium transition-all active:scale-[0.97] ${
                      isActive ? 'bg-electric/20 text-white' : 'text-ink-muted hover:bg-white/5 hover:text-white'
                    }`
                  }
                >
                  <Icon size={14} /> {label}
                </NavLink>
              ))}
            </div>
          )}

          {error && (
            <div className="mb-4 animate-fade-up rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-200">
              {error}
            </div>
          )}

          <div key={location.pathname} className="animate-page-enter">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}

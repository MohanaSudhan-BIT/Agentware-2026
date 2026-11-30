import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from '../App'

const status = {
  status: 'idle', current_node: '', active_run_id: null, last_run_at: null, next_run_at: null,
  scheduler_enabled: false, emergency_stop: false, emergency_reason: '', emergency_actor: '',
  emergency_triggered_at: null, demo_mode: true, ai_mode: 'demo', data_mode: 'demo',
  connected_sources: 1, source_health: [],
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('JobPilot shell', () => {
  it('renders the dashboard and live status', async () => {
    vi.stubGlobal('fetch', vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input)
      if (url.includes('/api/agent/status')) return Response.json(status)
      if (url.includes('/api/agent/logs')) return Response.json([])
      if (url.includes('/api/jobs')) return Response.json([])
      if (url.includes('/api/matches')) return Response.json([])
      if (url.includes('/api/applications')) return Response.json([])
      if (url.includes('/api/approvals')) return Response.json([])
      return Response.json({})
    }))
    render(<MemoryRouter><App /></MemoryRouter>)
    expect(await screen.findByText('Mission Overview')).toBeInTheDocument()
    await waitFor(() => expect(screen.getAllByText('idle').length).toBeGreaterThan(0))
  })
})
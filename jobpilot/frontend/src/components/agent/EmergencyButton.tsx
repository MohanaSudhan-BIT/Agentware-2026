import { AlertTriangle, Power } from 'lucide-react'
import { useState } from 'react'
import { api } from '../../lib/api'
import { Modal } from '../ui/Modal'

export function EmergencyButton({ compact = false }: { compact?: boolean }) {
  const [open, setOpen] = useState(false)
  const [reason, setReason] = useState('Judge requested immediate shutdown')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function activate() {
    setBusy(true)
    setError('')
    try {
      await api.post('/api/agent/emergency-stop', { reason, actor: 'dashboard' })
      setOpen(false)
      window.location.reload()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Emergency stop failed')
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <button className={`group ${compact ? 'btn-danger' : 'btn-danger w-full'}`} onClick={() => setOpen(true)}>
        <Power size={16} className="transition-transform duration-200 group-hover:scale-110" /> Emergency Kill Switch
      </button>
      <Modal
        open={open}
        title="Activate emergency kill switch?"
        onClose={() => setOpen(false)}
        footer={
          <>
            <button className="btn-ghost" onClick={() => setOpen(false)}>Cancel</button>
            <button className="btn-danger" disabled={busy || !reason.trim()} onClick={activate}>
              <AlertTriangle size={16} /> {busy ? 'Stopping…' : 'Stop everything'}
            </button>
          </>
        }
      >
        <p className="mb-3">This immediately blocks new runs, cancels scheduled executions, prevents sensitive actions, and preserves all records. Restart requires explicit authorization.</p>
        <label className="block">
          <span className="label">Reason</span>
          <textarea className="input min-h-[80px]" value={reason} onChange={(event) => setReason(event.target.value)} />
        </label>
        {error && <p className="mt-3 text-rose-300">{error}</p>}
      </Modal>
    </>
  )
}
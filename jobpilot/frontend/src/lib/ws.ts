export type SocketHandle = { close: () => void }

function resolveBase(): string {
  const explicit = import.meta.env.VITE_WS_URL as string | undefined
  if (explicit) return explicit.replace(/\/+$/, '')
  const apiBase = import.meta.env.VITE_API_URL as string | undefined
  if (apiBase) {
    return apiBase.replace(/^http(s?):\/\//i, 'ws$1://').replace(/\/+$/, '')
  }
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
  return `${protocol}://${window.location.host}`
}

export function connectAgentSocket(onMessage: (data: unknown) => void, onStatus: (connected: boolean) => void): SocketHandle {
  if (typeof WebSocket === 'undefined') {
    onStatus(false)
    return { close: () => undefined }
  }

  const url = `${resolveBase()}/ws/agent`
  let attempt = 0
  let stopped = false
  let socket: WebSocket | null = null
  let timer: number | undefined
  let closeOnOpen = false

  function scheduleReconnect() {
    if (stopped || timer !== undefined) return
    onStatus(false)
    const delay = Math.min(1000 * 2 ** attempt, 15000) + Math.random() * 300
    attempt += 1
    timer = window.setTimeout(() => {
      timer = undefined
      open()
    }, delay)
  }

  function open() {
    if (stopped) return
    let current: WebSocket
    try {
      current = new WebSocket(url)
      socket = current
    } catch {
      scheduleReconnect()
      return
    }
    current.onopen = () => {
      if (stopped || closeOnOpen) {
        current.close()
        return
      }
      attempt = 0
      onStatus(true)
    }
    current.onclose = () => {
      if (socket === current) socket = null
      scheduleReconnect()
    }
    current.onerror = () => {
      onStatus(false)
    }
    current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data && data.type === 'ping') return
        onMessage(data)
      } catch {
        onMessage(event.data)
      }
    }
  }

  open()

  return {
    close() {
      stopped = true
      if (timer !== undefined) {
        window.clearTimeout(timer)
        timer = undefined
      }
      if (socket) {
        if (socket.readyState === WebSocket.CONNECTING) {
          closeOnOpen = true
        } else {
          const current = socket
          socket = null
          current.onopen = null
          current.onclose = null
          current.onerror = null
          current.onmessage = null
          current.close()
        }
      }
    },
  }
}
import { useEffect, useRef } from 'react'

const INTERACTIVE_SELECTOR =
  'a, button, [role="button"], select, summary, .panel-interactive, [data-cursor="pointer"]'
const TEXT_INPUT_SELECTOR = 'input:not([type="checkbox"]):not([type="radio"]):not([type="range"]), textarea, [contenteditable="true"]'

export function CustomCursor() {
  const dotRef = useRef<HTMLDivElement | null>(null)
  const ringRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    if (typeof window.matchMedia !== 'function') return
    const finePointer = window.matchMedia('(pointer: fine)').matches
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    if (!finePointer || reducedMotion) return

    document.documentElement.classList.add('has-custom-cursor')

    let mouseX = -100
    let mouseY = -100
    let ringX = -100
    let ringY = -100
    let visible = false
    let pressed = false
    let mode: 'default' | 'pointer' | 'text' = 'default'
    let rafId = 0

    const applyVisuals = () => {
      const dot = dotRef.current
      const ring = ringRef.current
      if (!dot || !ring) return

      const opacity = visible ? '1' : '0'
      dot.style.opacity = opacity
      ring.style.opacity = opacity

      dot.dataset.mode = mode
      dot.dataset.pressed = String(pressed)
      ring.dataset.mode = mode
      ring.dataset.pressed = String(pressed)
    }

    const onMove = (e: MouseEvent) => {
      mouseX = e.clientX
      mouseY = e.clientY
      if (!visible) {
        ringX = mouseX
        ringY = mouseY
        visible = true
      }

      const target = e.target as HTMLElement | null
      if (target?.closest(TEXT_INPUT_SELECTOR)) {
        mode = 'text'
      } else if (target?.closest(INTERACTIVE_SELECTOR)) {
        mode = 'pointer'
      } else {
        mode = 'default'
      }
      applyVisuals()
    }

    const onDown = () => {
      pressed = true
      applyVisuals()
    }

    const onUp = () => {
      pressed = false
      applyVisuals()
    }

    const onLeave = () => {
      visible = false
      applyVisuals()
    }

    const tick = () => {
      ringX += (mouseX - ringX) * 0.2
      ringY += (mouseY - ringY) * 0.2

      if (dotRef.current) {
        dotRef.current.style.transform = `translate3d(${mouseX}px, ${mouseY}px, 0)`
      }
      if (ringRef.current) {
        ringRef.current.style.transform = `translate3d(${ringX}px, ${ringY}px, 0)`
      }
      rafId = window.requestAnimationFrame(tick)
    }

    window.addEventListener('mousemove', onMove, { passive: true })
    window.addEventListener('mousedown', onDown)
    window.addEventListener('mouseup', onUp)
    document.addEventListener('mouseleave', onLeave)
    rafId = window.requestAnimationFrame(tick)

    return () => {
      document.documentElement.classList.remove('has-custom-cursor')
      window.removeEventListener('mousemove', onMove)
      window.removeEventListener('mousedown', onDown)
      window.removeEventListener('mouseup', onUp)
      document.removeEventListener('mouseleave', onLeave)
      window.cancelAnimationFrame(rafId)
    }
  }, [])

  return (
    <div className="pointer-events-none fixed inset-0 z-[9999] hidden lg:block" aria-hidden="true">
      {/* Trailing outer ring */}
      <div
        ref={ringRef}
        className="custom-cursor-ring fixed left-0 top-0 opacity-0"
      />
      {/* Precision inner dot */}
      <div
        ref={dotRef}
        className="custom-cursor-dot fixed left-0 top-0 opacity-0"
      />
    </div>
  )
}

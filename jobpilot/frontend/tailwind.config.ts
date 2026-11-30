/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: { 950: '#070B18', 900: '#0B1226', 800: '#111A33', 700: '#18244A' },
        electric: '#2F6BFF',
        violet: '#7C4DFF',
        cyan: '#22D3EE',
        ink: { DEFAULT: '#E6EDF7', muted: '#8A9AB8' },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      boxShadow: {
        card: '0 18px 50px rgba(2, 8, 23, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.06)',
        'card-hover': '0 22px 60px rgba(2, 8, 23, 0.55), 0 0 28px rgba(47, 107, 255, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.1)',
        glow: '0 0 32px rgba(47, 107, 255, 0.35)',
        'glow-danger': '0 0 28px rgba(225, 29, 72, 0.38)',
      },
      keyframes: {
        'fade-up': {
          '0%': { opacity: '0', transform: 'translateY(10px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        'page-enter': {
          '0%': { opacity: '0', transform: 'translateY(18px) scale(0.985)', filter: 'blur(4px)' },
          '100%': { opacity: '1', transform: 'translateY(0) scale(1)', filter: 'blur(0)' },
        },
        'slide-in-left': {
          '0%': { opacity: '0', transform: 'translateX(-18px)' },
          '100%': { opacity: '1', transform: 'translateX(0)' },
        },
        'slide-down': {
          '0%': { opacity: '0', transform: 'translateY(-12px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        'route-bar': {
          '0%': { transform: 'scaleX(0)', opacity: '1' },
          '70%': { transform: 'scaleX(1)', opacity: '1' },
          '100%': { transform: 'scaleX(1)', opacity: '0' },
        },
        'fade-in': {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        'scale-in': {
          '0%': { opacity: '0', transform: 'scale(0.95) translateY(8px)' },
          '100%': { opacity: '1', transform: 'scale(1) translateY(0)' },
        },
        'float-slow': {
          '0%, 100%': { transform: 'translate(0px, 0px) scale(1)' },
          '50%': { transform: 'translate(18px, -14px) scale(1.06)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        'bar-grow': {
          '0%': { transform: 'scaleX(0)' },
          '100%': { transform: 'scaleX(1)' },
        },
      },
      animation: {
        'fade-up': 'fade-up 0.35s cubic-bezier(0.16, 1, 0.3, 1) both',
        'page-enter': 'page-enter 0.42s cubic-bezier(0.22, 1, 0.36, 1) both',
        'slide-in-left': 'slide-in-left 0.45s cubic-bezier(0.22, 1, 0.36, 1) both',
        'slide-down': 'slide-down 0.4s cubic-bezier(0.22, 1, 0.36, 1) both',
        'route-bar': 'route-bar 0.55s cubic-bezier(0.22, 1, 0.36, 1) both',
        'fade-in': 'fade-in 0.25s ease-out both',
        'scale-in': 'scale-in 0.28s cubic-bezier(0.16, 1, 0.3, 1) both',
        'float-slow': 'float-slow 14s ease-in-out infinite',
        shimmer: 'shimmer 2.2s linear infinite',
        'bar-grow': 'bar-grow 0.65s cubic-bezier(0.16, 1, 0.3, 1) both',
      },
    },
  },
  plugins: [],
}
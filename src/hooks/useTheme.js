import { useEffect, useState } from 'react'

const STORAGE_KEY = 'dayfold:theme'

const prefersDark = () =>
  window.matchMedia?.('(prefers-color-scheme: dark)').matches ?? false

// Theme lives as a .dark class on <html> (see index.css token overrides). The
// inline script in index.html applies it before first paint; this hook keeps
// it in sync afterwards and persists explicit choices only, so the default
// keeps following the OS preference until the user picks a theme.
// shortcut: no live reaction to OS preference changes mid-session (reload
// picks them up); add a matchMedia change listener if readers ever need it.
export default function useTheme() {
  const [theme, setTheme] = useState(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY)
      if (stored === 'dark' || stored === 'light') return stored
    } catch {
      // storage unavailable (private mode): fall through to the OS preference
    }
    return prefersDark() ? 'dark' : 'light'
  })

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
  }, [theme])

  const toggle = () =>
    setTheme((t) => {
      const next = t === 'dark' ? 'light' : 'dark'
      try {
        localStorage.setItem(STORAGE_KEY, next)
      } catch {
        // persistence is best-effort
      }
      return next
    })

  return [theme, toggle]
}

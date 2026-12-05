import { useEffect, useState } from 'react'

// Single data source (AGENTS.md §2): one fetch of the generated edition JSON.
// Returns { status: 'loading' | 'ready' | 'error', data, error }.
export default function useDayfoldData() {
  const [state, setState] = useState({ status: 'loading', data: null, error: null })

  useEffect(() => {
    let cancelled = false
    fetch(`${import.meta.env.BASE_URL}data/dayfold.json`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => !cancelled && setState({ status: 'ready', data, error: null }))
      .catch((error) => !cancelled && setState({ status: 'error', data: null, error }))
    return () => {
      cancelled = true
    }
  }, [])

  return state
}

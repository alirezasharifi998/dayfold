// Shared display formatters for dense broadsheet metadata.

export function compact(n) {
  if (typeof n !== 'number' || !Number.isFinite(n)) return '—'
  return new Intl.NumberFormat('en-US', {
    notation: 'compact',
    maximumFractionDigits: 1,
  }).format(n)
}

// "05 Dec" — compact dateline for story metadata.
export function dayMonth(value) {
  const d = value ? new Date(value) : null
  if (!d || Number.isNaN(d.valueOf())) return null
  return new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' }).format(d)
}

// "۱۹:۱۴" — compact Persian clock time for wire items.
export function faTime(value) {
  const d = value ? new Date(value) : null
  if (!d || Number.isNaN(d.valueOf())) return null
  try {
    return new Intl.DateTimeFormat('fa-IR', { hour: '2-digit', minute: '2-digit' }).format(d)
  } catch {
    return null
  }
}

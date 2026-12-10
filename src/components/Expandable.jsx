// Reusable expand/collapse surface: clicking anywhere toggles, as do Enter and
// Space; nested links and buttons keep their own behavior instead of toggling.
// Controlled on purpose — the caller owns the expanded state, so single-open
// accordions or multi-open lists are both possible.
export default function Expandable({ expanded, onToggle, className = '', children }) {
  const owned = (event) => Boolean(event.target?.closest?.('a, button'))
  return (
    <div
      role="button"
      tabIndex={0}
      aria-expanded={expanded}
      onClick={(event) => {
        if (!owned(event)) onToggle()
      }}
      onKeyDown={(event) => {
        if (owned(event) || (event.key !== 'Enter' && event.key !== ' ')) return
        event.preventDefault()
        onToggle()
      }}
      className={`cursor-pointer ${className}`}
    >
      {children}
    </div>
  )
}

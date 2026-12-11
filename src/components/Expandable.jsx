// Reusable expand/collapse surface: clicking anywhere toggles, as do Enter and
// Space; nested links and buttons keep their own behavior instead of toggling.
// A click that ends a text selection is a copy attempt, not a toggle, and
// modifier-key combos (Ctrl/Meta/Alt) pass through to the browser.
// Controlled on purpose — the caller owns the expanded state, so single-open
// accordions or multi-open lists are both possible.
// shortcut: focusables nested in a role="button" wrapper are not strict ARIA;
// splitting a real trigger button out would restructure every card — revisit
// if a screen-reader defect is ever reported against this pattern.
export default function Expandable({ expanded, onToggle, className = '', children }) {
  const owned = (event) => Boolean(event.target?.closest?.('a, button'))
  const selected = () => Boolean(window.getSelection()?.toString())
  return (
    <div
      role="button"
      tabIndex={0}
      aria-expanded={expanded}
      onClick={(event) => {
        if (!owned(event) && !selected()) onToggle()
      }}
      onKeyDown={(event) => {
        if (
          owned(event) ||
          event.ctrlKey ||
          event.metaKey ||
          event.altKey ||
          (event.key !== 'Enter' && event.key !== ' ')
        )
          return
        event.preventDefault()
        onToggle()
      }}
      className={`cursor-pointer ${className}`}
    >
      {children}
    </div>
  )
}

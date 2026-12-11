import { useEffect, useId, useRef } from 'react'
import { dayMonth } from '../utils/format.js'

// In-app reader sheet (Long Read + Research Radar). Renders the fullest text
// the pipeline could extract — full article or abstract — as plain paragraphs
// (backend strips HTML; frontend never renders untrusted markup). Provenance
// stays on the surface in three places: the badge under the title, the source
// link in the header, and the closing note after the body. `fa` comes from the
// opening section's category lang (items themselves carry no lang field).
export default function ArticleReader({ item, kind, source, fa = false, onClose }) {
  const titleId = useId()
  const sheetRef = useRef(null)
  const closeRef = useRef(null)

  useEffect(() => {
    const opener = document.activeElement
    closeRef.current?.focus()
    const prevOverflow = document.documentElement.style.overflow
    document.documentElement.style.overflow = 'hidden'
    const onKey = (event) => {
      if (event.key === 'Escape') {
        event.preventDefault()
        onClose()
        return
      }
      if (event.key !== 'Tab') return
      const focusables = sheetRef.current?.querySelectorAll('a[href], button')
      if (!focusables?.length) return
      const first = focusables[0]
      const last = focusables[focusables.length - 1]
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault()
        last.focus()
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault()
        first.focus()
      }
    }
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('keydown', onKey)
      document.documentElement.style.overflow = prevOverflow
      opener?.focus?.()
    }
  }, [onClose])

  if (!item) return null

  const body = item.full_text
  const badge =
    kind === 'paper'
      ? body
        ? 'Abstract · via'
        : 'No abstract · paper page at'
      : body
        ? 'Full text · via'
        : 'Summary only · full article at'
  const date = dayMonth(item.published_at)
  // Body copy set in the display serif (reading size), never the dense wire size.
  const bodyFont = fa
    ? 'font-persian text-[16px] leading-[2]'
    : 'font-serif text-[16px] leading-[1.75]'

  const paragraphs = (body || item.summary || '')
    .split('\n\n')
    .filter((p) => p.trim())

  return (
    <div
      className="fixed inset-0 z-50 overflow-y-auto bg-ink/80 p-0 sm:p-6"
      role="presentation"
      onClick={(event) => {
        if (event.target === event.currentTarget) onClose()
      }}
    >
      <div
        ref={sheetRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        className="mx-auto min-h-full w-full max-w-[720px] border-x border-rule bg-paper sm:min-h-0 sm:border-b"
      >
        <div className="sticky top-0 z-10 flex items-center justify-between gap-2 border-b border-rule bg-paper px-4 py-2 sm:px-6">
          <p className="text-[10px] font-semibold uppercase tracking-widest text-muted">
            {kind === 'paper' ? 'Research Radar' : 'Long Read'}
          </p>
          <button
            ref={closeRef}
            type="button"
            onClick={onClose}
            className="border border-rule px-2 py-0.5 font-mono text-[11px] text-muted transition-colors duration-200 hover:text-accent"
          >
            Close ✕
          </button>
        </div>

        <header className="px-4 pb-4 pt-5 sm:px-6">
          <p className="font-mono text-[10px] uppercase tracking-wider text-accent">
            {badge} <span className="text-muted">{source}</span>
          </p>
          <h1
            id={titleId}
            dir={fa ? 'rtl' : 'ltr'}
            lang={fa ? 'fa' : 'en'}
            className={`mt-2 text-[24px] leading-tight ${fa ? 'font-persian font-bold' : 'font-serif font-bold'}`}
          >
            {item.title}
          </h1>
          {kind === 'paper' && (item.authors ?? []).filter(Boolean).length > 0 && (
            <p dir="ltr" className="mt-1.5 text-[12px] text-muted">
              {(item.authors ?? []).filter(Boolean).join(', ')}
            </p>
          )}
          <p className="mt-2 flex flex-wrap items-baseline gap-x-3 gap-y-1 font-mono text-[10px] text-muted">
            {date && <span>{date}</span>}
            {item.url && (
              <a
                href={item.url}
                target="_blank"
                rel="noreferrer"
                className="uppercase tracking-wider text-accent transition-opacity duration-200 hover:opacity-80"
              >
                {fa ? 'منبع اصلی ↗' : `Read at ${source} ↗`}
              </a>
            )}
          </p>
        </header>

        <div className="border-t border-rule px-4 py-5 sm:px-6">
          {paragraphs.length > 0 ? (
            paragraphs.map((p, i) => (
              <p
                key={i}
                dir={fa ? 'rtl' : 'ltr'}
                lang={fa ? 'fa' : 'en'}
                className={`${bodyFont} ${i > 0 ? 'mt-4' : ''} ${body ? 'whitespace-pre-line' : ''}`}
              >
                {p}
              </p>
            ))
          ) : (
            <p dir={fa ? 'rtl' : 'ltr'} className={`${bodyFont} text-muted`}>
              {fa ? 'متن در دسترس نیست.' : 'No readable text was available for this item.'}
            </p>
          )}
          {body && (
            <p
              dir="ltr"
              className="mt-6 border-t border-rule pt-3 font-mono text-[10px] leading-relaxed text-muted"
            >
              Text reproduced from {source} for in-app reading. The complete piece,
              with its original formatting, lives at the source.
            </p>
          )}
          {!body && (
            <p
              dir={fa ? 'rtl' : 'ltr'}
              className="mt-6 border-t border-rule pt-3 font-mono text-[10px] leading-relaxed text-muted"
            >
              {fa
                ? 'متن کامل در دسترس نیست — ادامه در منبع اصلی.'
                : 'The full content is not available inside DAYFOLD — continue at the source.'}
            </p>
          )}
          {item.url && (
            <p className="mt-3">
              <a
                href={item.url}
                target="_blank"
                rel="noreferrer"
                className="font-mono text-[11px] uppercase tracking-wider text-accent transition-opacity duration-200 hover:opacity-80"
              >
                {fa ? 'منبع اصلی ↗' : `Open ${source} ↗`}
              </a>
            </p>
          )}
        </div>
      </div>
    </div>
  )
}

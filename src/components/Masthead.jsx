import WeatherWidget from './WeatherWidget.jsx'

const NAV = [
  { id: 'front-page', label: 'Front Page' },
  { id: 'tech-wire', label: 'Tech Wire' },
  { id: 'dev-desk', label: 'Dev Desk' },
  { id: 'culture', label: 'Culture' },
]

const gregorian = new Intl.DateTimeFormat('en-GB', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
})

const jalali = new Intl.DateTimeFormat('fa-IR-u-ca-persian', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
})

const editionTime = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric',
  month: 'short',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
  timeZone: 'Asia/Tehran',
})

function EarLabel({ children, stale }) {
  return (
    <div className="flex items-baseline justify-between gap-2">
      <h2 className="text-[10px] font-semibold uppercase tracking-widest text-muted">
        {children}
      </h2>
      {stale && (
        <span className="font-mono text-[10px] uppercase tracking-wider text-accent">stale</span>
      )}
    </div>
  )
}

// Right masthead ear: compact quote of the day, direction follows the quote's lang.
function QuoteEar({ quote }) {
  const item = quote?.item
  const fa = quote?.lang === 'fa'
  return (
    <div>
      <EarLabel stale={quote?.stale}>Quote of the Day</EarLabel>
      {item?.text ? (
        <figure dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'} className="mt-1.5">
          <blockquote
            className={
              fa
                ? 'font-persian text-[13px] leading-snug line-clamp-3'
                : 'font-serif text-[13.5px] italic leading-snug line-clamp-3'
            }
          >
            {fa ? `«${item.text}»` : `“${item.text}”`}
          </blockquote>
          {item.author && (
            <figcaption className="mt-1 text-[11px] text-muted">— {item.author}</figcaption>
          )}
        </figure>
      ) : (
        <p className="mt-1.5 text-[11px] text-muted">No quote in today&apos;s edition.</p>
      )}
    </div>
  )
}

// Classic broadsheet masthead: hairline dateline bar, ears flanking the wordmark,
// and a tight single-row section nav between 1px rules (no wasted whitespace).
export default function Masthead({ meta = {}, quote }) {
  const today = new Date()
  const generatedAt = meta.generated_at ? new Date(meta.generated_at) : null

  return (
    <header>
      {/* Top hairline bar: Gregorian date · Jalali date · last edition time */}
      <div className="grid grid-cols-1 gap-y-0.5 border-b border-rule py-1.5 text-[11px] uppercase tracking-wider text-muted sm:grid-cols-3">
        <span>{gregorian.format(today)}</span>
        <span
          className="font-persian normal-case tracking-normal sm:text-center"
          dir="rtl"
          lang="fa"
        >
          {jalali.format(today)}
        </span>
        <span className="font-mono normal-case tracking-normal sm:text-right">
          {generatedAt && !Number.isNaN(generatedAt.valueOf())
            ? `Last edition ${editionTime.format(generatedAt)}`
            : 'Last edition —'}
        </span>
      </div>

      {/* Masthead row: weather ear · wordmark · quote ear */}
      <div className="grid grid-cols-1 lg:grid-cols-12">
        <div className="order-2 border-b border-rule py-3 lg:order-1 lg:col-span-3 lg:border-b-0 lg:border-r lg:pr-4">
          <EarLabel>Weather — Live</EarLabel>
          <div className="mt-2">
            <WeatherWidget />
          </div>
        </div>

        <div className="order-1 border-b border-rule py-3 text-center lg:order-2 lg:col-span-6 lg:self-center lg:border-b-0">
          <h1 className="font-serif text-5xl font-bold tracking-tight md:text-6xl">DAYFOLD</h1>
          <p className="mt-1 font-serif text-sm italic text-muted">All in one. Just enough.</p>
        </div>

        <div className="order-3 py-3 lg:col-span-3 lg:border-l lg:pl-4">
          <QuoteEar quote={quote} />
        </div>
      </div>

      {/* Bottom hairline nav bar */}
      <nav className="border-y border-rule" aria-label="Sections">
        <ul className="flex flex-wrap items-center justify-center gap-x-6 gap-y-1 px-3 py-2 text-[11px] font-semibold uppercase tracking-widest">
          {NAV.map(({ id, label }) => (
            <li key={id}>
              <a
                href={`#${id}`}
                className="text-ink transition-colors duration-200 hover:text-accent"
              >
                {label}
              </a>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  )
}

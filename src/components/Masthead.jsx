import WeatherWidget from './WeatherWidget.jsx'
import useTheme from '../hooks/useTheme.js'

const NAV = [
  { id: 'front-page', label: 'Front Page' },
  { id: 'tech-wire', label: 'Tech Wire' },
  { id: 'dev-desk', label: 'Dev Desk' },
  { id: 'research', label: 'Research' },
  { id: 'culture', label: 'Culture' },
]

// Inline SVG icons: consistent stroke style with the column chevrons, and
// text punctuation would get bidi-mirrored inside RTL sections.
function SunIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="h-3.5 w-3.5"
    >
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
    </svg>
  )
}

function MoonIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="h-3.5 w-3.5"
    >
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
    </svg>
  )
}

// Light/dark switch for the whole edition. Shows the icon of the mode the
// reader would switch to, matching the accessible name.
function ThemeToggle() {
  const [theme, toggleTheme] = useTheme()
  const dark = theme === 'dark'
  const label = dark ? 'Switch to light mode' : 'Switch to dark mode'
  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label={label}
      title={label}
      className="shrink-0 border border-rule p-1 text-muted transition-colors duration-200 hover:text-accent"
    >
      {dark ? <SunIcon /> : <MoonIcon />}
    </button>
  )
}

const gregorian = new Intl.DateTimeFormat('en-GB', {
  weekday: 'short',
  day: 'numeric',
  month: 'short',
  year: 'numeric',
})

const jalali = new Intl.DateTimeFormat('fa-IR-u-ca-persian', {
  weekday: 'short',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
})

// One-line quote ticker on the surface tone, direction follows quote.lang.
function QuoteTicker({ quote }) {
  const item = quote?.item
  const fa = quote?.lang === 'fa'
  return (
    <div
      className="flex items-baseline gap-3 px-0.5"
      dir={fa ? 'rtl' : 'ltr'}
      lang={fa ? 'fa' : 'en'}
    >
      <span className="shrink-0 text-[10px] font-semibold uppercase tracking-widest text-muted">
        Quote of the Day
      </span>
      {item?.text ? (
        <p
          className={`min-w-0 flex-1 truncate text-[12px] leading-snug ${fa ? 'font-persian' : 'font-serif italic'}`}
        >
          {fa ? `«${item.text}»` : `“${item.text}”`}
          {item.author && <span className="text-muted"> — {item.author}</span>}
        </p>
      ) : (
        <p className="min-w-0 flex-1 truncate text-[12px] text-muted">
          No quote in today&apos;s edition.
        </p>
      )}
      {quote?.stale && (
        <span className="shrink-0 font-mono text-[10px] uppercase tracking-wider text-accent">
          stale
        </span>
      )}
    </div>
  )
}

// Ultra-compact masthead: one top bar (wordmark · dates · live weather),
// a thin nav strip, and a one-line quote ticker — no tall logo block.
export default function Masthead({ meta = {}, quote }) {
  const today = new Date()

  return (
    <header>
      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 border-b border-rule py-2">
        <div className="flex items-baseline gap-2">
          <h1 className="font-serif text-2xl font-bold tracking-tight md:text-3xl">DAYFOLD</h1>
          <p className="hidden font-serif text-xs italic text-muted sm:block">
            All in one. Just enough.
          </p>
        </div>

        <div className="flex items-baseline gap-3 text-[11px] text-muted">
          <span className="uppercase tracking-wider">{gregorian.format(today)}</span>
          <span className="font-persian" dir="rtl" lang="fa">
            {jalali.format(today)}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <ThemeToggle />
          <WeatherWidget />
        </div>
      </div>

      <nav className="border-b border-rule" aria-label="Sections">
        <ul className="flex flex-wrap items-center justify-center gap-x-5 gap-y-0.5 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-widest">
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

      <div className="border-b border-rule bg-surface px-3 py-1.5">
        <QuoteTicker quote={quote} />
      </div>
    </header>
  )
}

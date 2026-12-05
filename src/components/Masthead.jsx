const NAV = [
  { id: 'featured', label: 'Featured' },
  { id: 'ai-tech', label: 'AI & Tech' },
  { id: 'open-source', label: 'Open Source' },
  { id: 'discoveries', label: 'Discoveries' },
  { id: 'telegram', label: 'Telegram' },
  { id: 'iran-news', label: 'Iran News' },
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

export default function Masthead({ meta = {} }) {
  const today = new Date()
  const generatedAt = meta.generated_at ? new Date(meta.generated_at) : null

  return (
    <header>
      {/* Utility bar: dates + last edition timestamp */}
      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 border-b border-rule px-4 py-2 text-[11px] uppercase tracking-wider text-muted md:px-8">
        <span>{gregorian.format(today)}</span>
        <span className="font-persian normal-case tracking-normal" dir="rtl" lang="fa">
          {jalali.format(today)}
        </span>
        <span className="font-mono normal-case tracking-normal">
          {generatedAt && !Number.isNaN(generatedAt.valueOf())
            ? `Last edition ${editionTime.format(generatedAt)}`
            : 'Last edition —'}
        </span>
      </div>

      {/* Wordmark */}
      <div className="px-4 py-10 text-center md:py-12">
        <h1 className="font-serif text-6xl font-bold tracking-tight md:text-7xl">DAYFOLD</h1>
        <p className="mt-3 font-serif text-base italic text-muted">All in one. Just enough.</p>
      </div>

      {/* Category navigation */}
      <nav className="border-y border-rule" aria-label="Sections">
        <ul className="flex flex-wrap items-center justify-center gap-x-6 gap-y-1 px-4 py-2.5 text-[11px] font-semibold uppercase tracking-widest">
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

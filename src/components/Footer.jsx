// Known aggregator home pages for colophon source links. Sources without an
// entry here render as plain text (no invented URLs).
const SOURCE_LINKS = {
  GitHub: 'https://github.com',
  'Hugging Face': 'https://huggingface.co',
  ISNA: 'https://www.isna.ir',
  Telegram: 'https://telegram.org',
  Ganjoor: 'https://ganjoor.net',
  'Open Library': 'https://openlibrary.org',
  Wikipedia: 'https://www.wikipedia.org',
  'Product Hunt': 'https://www.producthunt.com',
  'Hacker News': 'https://news.ycombinator.com',
  Digiato: 'https://digiato.com',
}

const editionStamp = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
  timeZone: 'Asia/Tehran',
})

// Compact newspaper colophon: double hairline above, two tight rows.
export default function Footer({ meta = {}, categories = {} }) {
  const sources = [
    ...new Set(Object.values(categories).map((c) => c?.source).filter(Boolean)),
  ]
  const stale = Object.values(categories).some((c) => c?.stale === true)
  const generatedAt = meta.generated_at ? new Date(meta.generated_at) : null
  const stampValid = generatedAt && !Number.isNaN(generatedAt.valueOf())

  return (
    <footer aria-label="Colophon">
      <div className="h-[3px] border-y border-rule" aria-hidden="true" />
      <div className="py-3">
        <div className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-2">
          <p className="font-serif text-lg font-bold tracking-tight">DAYFOLD</p>
          <ul dir="ltr" className="flex flex-wrap items-baseline gap-x-3 gap-y-1 font-mono text-[10px] text-muted">
            {sources.map((s) => (
              <li key={s}>
                {SOURCE_LINKS[s] ? (
                  <a
                    href={SOURCE_LINKS[s]}
                    target="_blank"
                    rel="noreferrer"
                    className="transition-colors duration-200 hover:text-accent"
                  >
                    {s}
                  </a>
                ) : (
                  s
                )}
              </li>
            ))}
          </ul>
        </div>
        <div className="mt-2 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 border-t border-rule pt-2">
          <p dir="ltr" className="font-mono text-[10px] text-muted">
            {stampValid
              ? `Edition generated ${editionStamp.format(generatedAt)} (Tehran)`
              : 'Edition timestamp unavailable'}
          </p>
          {stale ? (
            <span className="border border-accent px-1.5 py-0.5 font-mono text-[9px] uppercase tracking-widest text-accent">
              Stale sections
            </span>
          ) : (
            <span className="font-mono text-[10px] text-muted">All sections current</span>
          )}
        </div>
      </div>
    </footer>
  )
}

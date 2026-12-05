import Masthead from './components/Masthead.jsx'
import DailyOverview from './components/DailyOverview.jsx'
import useDayfoldData from './hooks/useDayfoldData.js'

const SECTIONS = [
  { id: 'featured', label: 'Featured' },
  { id: 'ai-tech', label: 'AI & Tech' },
  { id: 'open-source', label: 'Open Source' },
  { id: 'discoveries', label: 'Discoveries' },
  { id: 'telegram', label: 'Telegram' },
  { id: 'iran-news', label: 'Iran News' },
  { id: 'culture', label: 'Culture' },
]

export default function App() {
  const { status, data, error } = useDayfoldData()

  if (status === 'loading') {
    return (
      <div className="grid min-h-screen place-items-center bg-paper">
        <p className="text-sm text-muted">Setting today&apos;s edition…</p>
      </div>
    )
  }

  if (status === 'error') {
    return (
      <div className="grid min-h-screen place-items-center bg-paper">
        <p className="text-sm text-muted">
          Could not load the edition ({error?.message}). Please refresh.
        </p>
      </div>
    )
  }

  const stale = Object.values(data?.categories ?? {}).some((c) => c?.stale === true)

  return (
    <div className="min-h-screen bg-paper text-ink">
      <div className="mx-auto max-w-6xl border-x border-rule">
        <Masthead meta={data.meta} />

        {stale && (
          <p className="border-b border-rule bg-surface px-4 py-2 text-xs text-accent md:px-8">
            Some sections could not be refreshed — showing the latest available data.
          </p>
        )}

        <DailyOverview quote={data.categories?.quote} hafez={data.categories?.hafez} />

        <main>
          {SECTIONS.map(({ id, label }) => (
            <section
              key={id}
              id={id}
              className="scroll-mt-6 border-b border-rule px-4 py-12 md:px-8"
            >
              <h2 className="text-xs font-semibold uppercase tracking-widest text-muted">
                {label}
              </h2>
              <p className="mt-3 max-w-xl font-serif italic text-muted">
                This section arrives with Phase&nbsp;2 of the frontend build-out.
              </p>
            </section>
          ))}
        </main>
      </div>
    </div>
  )
}

import Masthead from './components/Masthead.jsx'
import FrontPage from './components/FrontPage.jsx'
import DevDesk from './components/DevDesk.jsx'
import ResearchRadar from './components/ResearchRadar.jsx'
import CultureBand from './components/CultureBand.jsx'
import Footer from './components/Footer.jsx'
import useDayfoldData from './hooks/useDayfoldData.js'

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

  const categories = data.categories ?? {}
  const anyStale = Object.values(categories).some((c) => c?.stale === true)

  return (
    <div className="min-h-screen bg-paper text-ink">
      <div className="mx-auto max-w-[1440px] border-x border-rule px-3 md:px-4">
        <Masthead meta={data.meta} quote={categories.quote} />

        {anyStale && (
          <p className="border-b border-rule py-1.5 text-[11px] text-accent">
            Some sections could not be refreshed — showing the latest available data.
          </p>
        )}

        <main>
          <FrontPage data={data} />
          <DevDesk categories={categories} />
          <ResearchRadar cat={categories.research_radar} />
          <CultureBand categories={categories} />
        </main>

        <Footer meta={data.meta} categories={categories} />
      </div>
    </div>
  )
}

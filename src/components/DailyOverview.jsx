import { useState } from 'react'
import WeatherWidget from './WeatherWidget.jsx'

function ColumnLabel({ children, stale }) {
  return (
    <div className="flex items-center justify-between gap-2 border-b border-rule pb-2">
      <h3 className="text-[11px] font-semibold uppercase tracking-widest text-muted">
        {children}
      </h3>
      {stale && (
        <span className="text-[10px] font-medium uppercase tracking-wider text-accent">Stale</span>
      )}
    </div>
  )
}

function QuoteColumn({ quote }) {
  const item = quote?.item
  const fa = quote?.lang === 'fa'
  return (
    <figure dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'}>
      {item?.text ? (
        <>
          <blockquote
            className={
              fa
                ? 'font-persian text-lg leading-loose'
                : 'font-serif text-lg italic leading-relaxed'
            }
          >
            {fa ? `«${item.text}»` : `“${item.text}”`}
          </blockquote>
          {item.author && (
            <figcaption className="mt-3 text-xs text-muted">— {item.author}</figcaption>
          )}
        </>
      ) : (
        <p className="text-sm text-muted">No quote in today&apos;s edition.</p>
      )}
    </figure>
  )
}

function HafezColumn({ hafez }) {
  const [full, setFull] = useState(false)
  const item = hafez?.item
  const verses = item?.verses ?? []
  // Ganjoor delivers hemistichs; two consecutive entries form one couplet.
  const couplets = []
  for (let i = 0; i < verses.length; i += 2) couplets.push([verses[i], verses[i + 1] ?? ''])
  const shown = full ? couplets : couplets.slice(0, 2)

  return (
    <div dir="rtl" lang="fa" className="font-persian">
      {item?.title && <p className="text-sm font-bold">{item.title}</p>}
      {couplets.length > 0 ? (
        <div className="mt-3 space-y-2.5 leading-relaxed">
          {shown.map(([a, b], i) => (
            <div key={i} className="grid grid-cols-2 gap-x-5">
              <span>{a}</span>
              <span>{b}</span>
            </div>
          ))}
        </div>
      ) : (
        <p className="mt-3 text-sm text-muted">امروز غزلی ثبت نشده است.</p>
      )}
      <div className="mt-3 flex items-center justify-between gap-3 text-sm">
        {couplets.length > 2 ? (
          <button
            type="button"
            onClick={() => setFull(!full)}
            className="text-accent underline-offset-4 hover:underline"
          >
            {full ? 'نمایش کمتر' : 'ادامهٔ غزل'}
          </button>
        ) : (
          <span />
        )}
        {item?.url && (
          <a
            href={item.url}
            target="_blank"
            rel="noreferrer"
            className="text-muted underline-offset-4 hover:text-accent hover:underline"
          >
            در گنجور
          </a>
        )}
      </div>
    </div>
  )
}

export default function DailyOverview({ quote, hafez }) {
  return (
    <section aria-label="Daily overview" className="border-b border-rule bg-surface">
      <div className="grid grid-cols-1 divide-y divide-rule md:grid-cols-3 md:divide-x md:divide-y-0">
        <div className="px-4 py-5 md:px-6 md:py-6">
          <ColumnLabel>Weather — Live</ColumnLabel>
          <div className="mt-4">
            <WeatherWidget />
          </div>
        </div>
        <div className="px-4 py-5 md:px-6 md:py-6">
          <ColumnLabel stale={quote?.stale}>Quote of the Day</ColumnLabel>
          <div className="mt-4">
            <QuoteColumn quote={quote} />
          </div>
        </div>
        <div className="px-4 py-5 md:px-6 md:py-6">
          <ColumnLabel stale={hafez?.stale}>Daily Hafez</ColumnLabel>
          <div className="mt-4">
            <HafezColumn hafez={hafez} />
          </div>
        </div>
      </div>
    </section>
  )
}

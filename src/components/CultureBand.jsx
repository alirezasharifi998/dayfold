import SectionHead from './SectionHead.jsx'
import LongReadCol from './LongRead.jsx'

// Right band — On This Day timeline (lang-aware): bold accent mono year + event text.
function OnThisDayCol({ cat }) {
  const fa = cat?.lang === 'fa'
  const items = (cat?.items ?? []).slice(0, 8)
  return (
    <div
      dir={fa ? 'rtl' : 'ltr'}
      lang={fa ? 'fa' : 'en'}
      className={`py-3 lg:col-span-5 lg:pl-4 ${fa ? '' : 'text-left'}`}
    >
      <SectionHead
        title={fa ? 'در چنین روزی' : 'On This Day'}
        lang={cat?.lang ?? 'en'}
        source={cat?.source}
        stale={cat?.stale}
      />
      {items.length === 0 ? (
        <p className="py-4 text-[13px] text-muted">
          {fa ? 'رویدادی ثبت نشده است.' : 'No events in today’s edition.'}
        </p>
      ) : (
        <ul className="pt-1">
          {items.map((ev, i) => (
            <li key={i} className={`flex gap-3 py-2 ${i < items.length - 1 ? 'border-b border-rule' : ''}`}>
              <span dir="ltr" className="shrink-0 font-mono text-[13px] font-semibold text-accent">
                {ev.year}
              </span>
              {ev.url ? (
                <a
                  href={ev.url}
                  target="_blank"
                  rel="noreferrer"
                  className={`min-w-0 flex-1 text-[12.5px] leading-snug transition-colors duration-200 hover:text-accent ${fa ? 'font-persian' : 'font-sans'}`}
                >
                  {ev.text}
                </a>
              ) : (
                <p className={`min-w-0 flex-1 text-[12.5px] leading-snug ${fa ? 'font-persian' : 'font-sans'}`}>
                  {ev.text}
                </p>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

// Bottom band: long read & history, 7/5 split with hairline rules.
export default function CultureBand({ categories = {} }) {
  return (
    <section id="culture" aria-label="Culture and history" className="scroll-mt-2">
      <div className="grid grid-cols-1 divide-y divide-rule lg:grid-cols-12 lg:divide-x lg:divide-y-0">
        <LongReadCol cat={categories.long_read} />
        <OnThisDayCol cat={categories.on_this_day} />
      </div>
    </section>
  )
}

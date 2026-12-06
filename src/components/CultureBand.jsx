import SectionHead from './SectionHead.jsx'

// Left band — books row (RTL, Vazirmatn): crisp cover thumbnails with a clean
// typographic fallback cover when no image is available.
function BooksCol({ cat }) {
  const fa = cat?.lang === 'fa'
  const items = (cat?.items ?? []).slice(0, 8)
  return (
    <div dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'} className="py-3 lg:col-span-7 lg:pr-4">
      <SectionHead
        title={fa ? 'کتاب‌های امروز' : 'Books'}
        lang={cat?.lang ?? 'en'}
        source={cat?.source}
        stale={cat?.stale}
      />
      {items.length === 0 ? (
        <p className="py-5 text-center text-[13px] text-muted">
          {fa ? 'در این شماره فهرست کتابی منتشر نشده است.' : 'No books in today’s edition.'}
        </p>
      ) : (
        <ul className="grid grid-cols-2 gap-3 pt-3 sm:grid-cols-3 lg:grid-cols-5">
          {items.map((b, i) => (
            <li key={i}>
              <a href={b.url} target="_blank" rel="noreferrer" className="group block min-w-0">
                {/* spine fallback is the base layer; the cover image sits on top
                    and hides itself if it fails to load */}
                <span className="relative grid aspect-[2/3] w-full place-items-center border border-rule bg-surface p-2 text-center">
                  <span
                    aria-hidden="true"
                    className="absolute inset-y-1 start-1 w-0.5 bg-accent/30"
                  />
                  <span className="font-persian text-[11px] font-semibold leading-snug text-muted line-clamp-3">
                    {b.title}
                  </span>
                  {b.image && (
                    <img
                      src={b.image}
                      alt=""
                      loading="lazy"
                      onError={(e) => {
                        e.currentTarget.style.display = 'none'
                      }}
                      className="absolute inset-0 h-full w-full object-cover"
                    />
                  )}
                </span>
                <span
                  className={`mt-1.5 block text-[12px] leading-snug line-clamp-2 transition-colors duration-200 group-hover:text-accent ${fa ? 'font-persian font-semibold' : 'font-sans font-semibold'}`}
                >
                  {b.title}
                </span>
                <span dir="ltr" className="mt-0.5 block font-mono text-[10px] text-muted">
                  {b.author}
                  {b.year ? ` · ${b.year}` : ''}
                </span>
              </a>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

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

// Bottom band: culture & history, 7/5 split with hairline rules.
export default function CultureBand({ categories = {} }) {
  return (
    <section id="culture" aria-label="Culture and history" className="scroll-mt-2">
      <div className="grid grid-cols-1 divide-y divide-rule lg:grid-cols-12 lg:divide-x lg:divide-y-0">
        <BooksCol cat={categories.books} />
        <OnThisDayCol cat={categories.on_this_day} />
      </div>
    </section>
  )
}

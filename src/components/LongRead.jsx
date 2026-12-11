import SectionHead from './SectionHead.jsx'
import { dayMonth } from '../utils/format.js'

// Headline font pairing per AGENTS.md §4: Vazirmatn bold for Persian,
// Newsreader bold for English display type.
const headlineFont = (fa) => (fa ? 'font-persian font-bold' : 'font-serif font-bold')

// Left band — Long Read features well (lang-aware): the lead essay gets display
// type and its full teaser (summaries are capped, not full article text — the
// original link is the only way to read on); further picks are slim serif rows.
function LongReadCol({ cat }) {
  const fa = cat?.lang === 'fa'
  const items = (cat?.items ?? []).slice(0, 8)
  const feature = items[0]
  const rest = items.slice(1)
  const featureDate = dayMonth(feature?.published_at)

  return (
    <div dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'} className="py-3 lg:col-span-7 lg:pr-4">
      <SectionHead
        title={fa ? 'خواندنی امروز' : 'Long Read'}
        lang={cat?.lang ?? 'en'}
        source={cat?.source}
        stale={cat?.stale}
      />
      {items.length === 0 ? (
        <p className="py-5 text-center text-[13px] text-muted">
          {fa ? 'در این شماره خواندنی منتشر نشده است.' : 'No long read in today’s edition.'}
        </p>
      ) : (
        <>
          <article className="pt-3">
            {feature.image && (
              <img
                src={feature.image}
                alt=""
                loading="lazy"
                onError={(e) => {
                  e.currentTarget.style.display = 'none'
                }}
                className="aspect-[16/9] w-full border border-rule object-cover"
              />
            )}
            <h3 className={`mt-2.5 text-[22px] leading-tight ${headlineFont(fa)}`}>
              <a
                href={feature.url}
                target="_blank"
                rel="noreferrer"
                className="transition-colors duration-200 hover:text-accent"
              >
                {feature.title}
              </a>
            </h3>
            {feature.summary && (
              <p
                className={`mt-2 text-[13px] leading-relaxed text-muted ${fa ? 'font-persian' : 'font-sans'}`}
              >
                {feature.summary}
              </p>
            )}
            <p className="mt-2 flex items-baseline gap-3 font-mono text-[10px] text-muted">
              <span>{cat?.source}</span>
              {featureDate && <span>{featureDate}</span>}
              {feature.url && (
                <a
                  href={feature.url}
                  target="_blank"
                  rel="noreferrer"
                  className="font-mono text-[10px] uppercase tracking-wider text-accent transition-opacity duration-200 hover:opacity-80"
                >
                  {fa ? 'خواندن متن کامل ↗' : 'Read the original ↗'}
                </a>
              )}
            </p>
          </article>
          {rest.length > 0 && (
            <ul className="mt-1 border-t border-rule">
              {rest.map((it, i) => {
                const date = dayMonth(it.published_at)
                return (
                  <li
                    key={i}
                    className={`py-2.5 ${i < rest.length - 1 ? 'border-b border-rule' : ''}`}
                  >
                    <a
                      href={it.url}
                      target="_blank"
                      rel="noreferrer"
                      className="group block min-w-0"
                    >
                      <span
                        className={`block text-[14px] leading-snug transition-colors duration-200 group-hover:text-accent ${headlineFont(fa)}`}
                      >
                        {it.title}
                      </span>
                      {it.summary && (
                        <span
                          className={`mt-0.5 block text-[12px] leading-snug text-muted line-clamp-1 ${fa ? 'font-persian' : 'font-sans'}`}
                        >
                          {it.summary}
                        </span>
                      )}
                      {date && (
                        <span className="mt-0.5 block font-mono text-[10px] text-muted">
                          {date}
                        </span>
                      )}
                    </a>
                  </li>
                )
              })}
            </ul>
          )}
        </>
      )}
    </div>
  )
}

export default LongReadCol

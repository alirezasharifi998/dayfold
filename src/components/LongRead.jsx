import { useState } from 'react'
import ArticleReader from './ArticleReader.jsx'
import SectionHead from './SectionHead.jsx'
import { dayMonth } from '../utils/format.js'

// Headline font pairing per AGENTS.md §4: Vazirmatn bold for Persian,
// Newsreader bold for English display type.
const headlineFont = (fa) => (fa ? 'font-persian font-bold' : 'font-serif font-bold')

// Title trigger for the in-app reader: a real button (keyboard/announce as a
// control), styled like the display headline. The external source link stays
// a separate visible affordance on the card.
function TitleButton({ title, fa, onOpen, className = '' }) {
  return (
    <button
      type="button"
      onClick={onOpen}
      className={`block min-w-0 w-full cursor-pointer text-start transition-colors duration-200 hover:text-accent ${className}`}
    >
      <span className={headlineFont(fa)}>{title}</span>
    </button>
  )
}

// Left band — Long Read features well (lang-aware): the lead essay gets display
// type and its teaser; every title opens the in-app reader, and the source link
// remains visible on the card and inside the reader. Further picks are slim
// serif rows.
function LongReadCol({ cat }) {
  const fa = cat?.lang === 'fa'
  const items = (cat?.items ?? []).slice(0, 8)
  const feature = items[0]
  const rest = items.slice(1)
  const featureDate = dayMonth(feature?.published_at)
  const [readerIdx, setReaderIdx] = useState(null)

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
            <h3 className="mt-2.5 text-[22px] leading-tight">
              <TitleButton
                title={feature.title}
                fa={fa}
                onOpen={() => setReaderIdx(0)}
              />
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
                  className="uppercase tracking-wider text-muted transition-colors duration-200 hover:text-accent"
                >
                  {fa ? 'منبع اصلی ↗' : 'Source ↗'}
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
                    <h4 className="min-w-0">
                      <TitleButton
                        title={it.title}
                        fa={fa}
                        onOpen={() => setReaderIdx(i + 1)}
                        className="text-[14px] leading-snug"
                      />
                    </h4>
                    {it.summary && (
                      <p
                        className={`mt-0.5 text-[12px] leading-snug text-muted line-clamp-1 ${fa ? 'font-persian' : 'font-sans'}`}
                      >
                        {it.summary}
                      </p>
                    )}
                    {date && (
                      <p className="mt-0.5 font-mono text-[10px] text-muted">{date}</p>
                    )}
                  </li>
                )
              })}
            </ul>
          )}
        </>
      )}
      {readerIdx !== null && items[readerIdx] && (
        <ArticleReader
          item={items[readerIdx]}
          kind="article"
          source={cat?.source}
          fa={fa}
          onClose={() => setReaderIdx(null)}
        />
      )}
    </div>
  )
}

export default LongReadCol

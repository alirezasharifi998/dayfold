import SectionHead from './SectionHead.jsx'
import HafezBox from './HafezBox.jsx'
import { dayMonth, faTime } from '../utils/format.js'

// Headline font pairing per AGENTS.md §4: Vazirmatn bold for Persian,
// Newsreader bold for English display type.
const headlineFont = (fa) => (fa ? 'font-persian font-bold' : 'font-serif font-bold')
const wireFont = (fa) => (fa ? 'font-persian font-semibold' : 'font-sans font-semibold')

function LeadStory({ story }) {
  if (!story) {
    return <p className="py-6 text-center text-sm text-muted">No lead story in today&apos;s edition.</p>
  }
  const fa = story.lang === 'fa'
  const dateline = dayMonth(story.published_at)
  return (
    <article dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'}>
      {story.image && (
        <img
          src={story.image}
          alt=""
          loading="lazy"
          className="aspect-[16/9] w-full border border-rule object-cover"
        />
      )}
      {story.category && (
        <p className="mt-2 text-[10px] font-semibold uppercase tracking-widest text-accent">
          {story.category}
        </p>
      )}
      <h2 className={`mt-1.5 text-[22px] leading-tight ${headlineFont(fa)}`}>
        <a
          href={story.url}
          target="_blank"
          rel="noreferrer"
          className="transition-colors duration-200 hover:text-accent"
        >
          {story.title}
        </a>
      </h2>
      {story.summary && (
        <p
          className={`mt-1.5 text-[13px] leading-snug text-muted line-clamp-2 ${fa ? 'font-persian' : 'font-sans'}`}
        >
          {story.summary}
        </p>
      )}
      <p className="mt-1.5 font-mono text-[11px] text-muted">
        {story.source}
        {dateline ? ` · ${dateline}` : ''}
      </p>
    </article>
  )
}

function SubStory({ story, side }) {
  if (!story) return null
  const fa = story.lang === 'fa'
  return (
    <article
      dir={fa ? 'rtl' : 'ltr'}
      lang={fa ? 'fa' : 'en'}
      className={side === 'left' ? 'pb-3 sm:pb-0 sm:pr-4' : 'pt-3 sm:pt-0 sm:pl-4'}
    >
      <h3 className={`text-[15px] leading-snug ${headlineFont(fa)}`}>
        <a
          href={story.url}
          target="_blank"
          rel="noreferrer"
          className="transition-colors duration-200 hover:text-accent"
        >
          {story.title}
        </a>
      </h3>
      {story.summary && (
        <p
          className={`mt-1 text-[12.5px] leading-snug text-muted line-clamp-2 ${fa ? 'font-persian' : 'font-sans'}`}
        >
          {story.summary}
        </p>
      )}
      <p className="mt-1 font-mono text-[10px] text-muted">
        {story.source}
      </p>
    </article>
  )
}

// AI & Tech wire inside the center column; carries the #tech-wire anchor.
// All available items (up to 12) deduplicated against the featured rail:
// top 4 as thumbnail cards with 2-line summaries, the rest as a 1-line list.
function TechWire({ cat, featured = [] }) {
  const fa = cat?.lang === 'fa'
  const seen = new Set(featured.map((f) => f.url).filter(Boolean))
  const items = (cat?.items ?? []).filter((it) => !seen.has(it.url)).slice(0, 12)
  const cards = items.slice(0, 4)
  const rest = items.slice(4)
  return (
    <div id="tech-wire" className="mt-3 scroll-mt-2">
      <SectionHead
        title={fa ? 'هوش مصنوعی و فناوری' : 'AI & Tech'}
        lang={cat?.lang ?? 'en'}
        source={cat?.source}
        stale={cat?.stale}
      />
      {items.length === 0 ? (
        <p className="py-4 text-[13px] text-muted">No items in today&apos;s edition.</p>
      ) : (
        <>
          <ul className="grid grid-cols-1 gap-x-4 sm:grid-cols-2">
            {cards.map((it, i) => (
              <li
                key={i}
                dir={fa ? 'rtl' : 'ltr'}
                className="border-b border-rule py-2.5 last:border-b-0 sm:[&:nth-last-child(-n+2)]:border-b-0"
              >
                <a href={it.url} target="_blank" rel="noreferrer" className="group block min-w-0">
                  {it.image && (
                    <img
                      src={it.image}
                      alt=""
                      loading="lazy"
                      className="aspect-[16/10] w-full border border-rule object-cover"
                    />
                  )}
                  <span
                    className={`mt-1.5 block text-[13px] leading-snug transition-colors duration-200 group-hover:text-accent ${wireFont(fa)}`}
                  >
                    {it.title}
                  </span>
                  {it.summary && (
                    <span
                      className={`mt-0.5 block text-[12px] leading-snug text-muted line-clamp-2 ${fa ? 'font-persian' : 'font-sans'}`}
                    >
                      {it.summary}
                    </span>
                  )}
                </a>
              </li>
            ))}
          </ul>
          {rest.length > 0 && (
            <ul>
              {rest.map((it, i) => {
                const time = faTime(it.published_at)
                return (
                  <li
                    key={i}
                    dir={fa ? 'rtl' : 'ltr'}
                    className={`border-b border-rule py-1.5 ${i < rest.length - 1 ? '' : 'border-b-0'}`}
                  >
                    <a
                      href={it.url}
                      target="_blank"
                      rel="noreferrer"
                      className="group flex items-baseline justify-between gap-3"
                    >
                      <span
                        className={`min-w-0 truncate text-[12.5px] leading-snug transition-colors duration-200 group-hover:text-accent ${wireFont(fa)}`}
                      >
                        {it.title}
                      </span>
                      {time && (
                        <span className="shrink-0 font-mono text-[10px] text-muted">{time}</span>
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

// Left zone: Iran wire (RTL), 12 items — thumbnails on the top 3,
// 2-line summaries for those, 1-line summaries for the rest.
function IranColumn({ cat }) {
  const fa = cat?.lang === 'fa'
  const items = (cat?.items ?? []).slice(0, 12)
  return (
    <div dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'}>
      <SectionHead
        title={fa ? 'اخبار ایران' : 'Iran News'}
        subtitle={fa ? 'Iran News' : undefined}
        lang={cat?.lang ?? 'en'}
        source={cat?.source}
        stale={cat?.stale}
      />
      {items.length === 0 ? (
        <p className="py-4 text-[13px] text-muted">No items in today&apos;s edition.</p>
      ) : (
        <ul>
          {items.map((it, i) => (
            <li key={i} className={`py-2 ${i < items.length - 1 ? 'border-b border-rule' : ''}`}>
              <a href={it.url} target="_blank" rel="noreferrer" className="group flex gap-2.5">
                {i < 3 && it.image && (
                  <img
                    src={it.image}
                    alt=""
                    loading="lazy"
                    className="h-14 w-14 shrink-0 border border-rule object-cover"
                  />
                )}
                <span className="min-w-0 flex-1">
                  <span
                    className={`block text-[13px] leading-snug transition-colors duration-200 group-hover:text-accent ${wireFont(fa)}`}
                  >
                    {it.title}
                  </span>
                  {it.summary && (
                    <span
                      className={`mt-0.5 block text-[12px] leading-snug text-muted ${i < 3 ? 'line-clamp-2' : 'line-clamp-1'} ${fa ? 'font-persian' : 'font-sans'}`}
                    >
                      {it.summary}
                    </span>
                  )}
                </span>
              </a>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

// Right zone, lower half: Linuxor Telegram dispatches (RTL) with Persian timestamps
// and a thumbnail when the dispatch carries a photo.
function TelegramColumn({ cat }) {
  const fa = cat?.lang === 'fa'
  const items = (cat?.items ?? []).slice(0, 12)
  return (
    <div dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'} className="pt-3">
      <SectionHead
        title={fa ? 'لینوکسور در تلگرام' : 'Telegram Dispatches'}
        subtitle={fa ? 'Telegram' : undefined}
        lang={cat?.lang ?? 'en'}
        source={cat?.source}
        stale={cat?.stale}
      />
      {items.length === 0 ? (
        <p className="py-4 text-[13px] text-muted">No dispatches in today&apos;s edition.</p>
      ) : (
        <ul>
          {items.map((it, i) => {
            const time = faTime(it.published_at)
            return (
              <li
                key={i}
                className={`py-2 ${i < items.length - 1 ? 'border-b border-rule' : ''}`}
              >
                <a href={it.url} target="_blank" rel="noreferrer" className="group flex gap-2.5">
                  {it.image && (
                    <img
                      src={it.image}
                      alt=""
                      loading="lazy"
                      className="h-12 w-12 shrink-0 border border-rule object-cover"
                    />
                  )}
                  <span className="min-w-0 flex-1">
                    <span
                      className={`block text-[12.5px] leading-snug transition-colors duration-200 group-hover:text-accent line-clamp-2 ${wireFont(fa)}`}
                    >
                      {it.title}
                    </span>
                    {time && (
                      <span className="mt-0.5 block font-mono text-[10px] text-muted">{time}</span>
                    )}
                  </span>
                </a>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}

// Above-the-fold front page: 12-column 3-zone broadsheet grid.
// Left: Iran wire (RTL). Center: lead + featured pair + AI/Tech wire.
// Right: Daily Hafez surface box + Telegram wire (both RTL).
export default function FrontPage({ data }) {
  const cats = data?.categories ?? {}
  const featured = data?.featured ?? []
  const hafez = cats.hafez

  return (
    <section id="front-page" aria-label="Front page" className="scroll-mt-2 border-b border-rule">
      <div className="grid grid-cols-1 divide-y divide-rule lg:grid-cols-12 lg:divide-x lg:divide-y-0">
        <div className="py-3 lg:col-span-3 lg:pr-4">
          <IranColumn cat={cats.iran_news} />
        </div>

        <div className="py-3 lg:col-span-6 lg:px-4">
          <LeadStory story={featured[0]} />
          {featured.length > 1 && (
            <div className="mt-3 grid grid-cols-1 divide-y divide-rule border-t border-rule pt-3 sm:grid-cols-2 sm:divide-x sm:divide-y-0">
              <SubStory story={featured[1]} side="left" />
              <SubStory story={featured[2]} side="right" />
            </div>
          )}
          <TechWire cat={cats.ai_tech} featured={featured} />
        </div>

        <div className="py-3 lg:col-span-3 lg:pl-4">
          <div className="border-b border-rule bg-surface p-3">
            <div className="flex items-baseline justify-between gap-2">
              <h3 className="text-[10px] font-semibold uppercase tracking-widest text-muted">
                Daily Hafez
              </h3>
              {hafez?.stale && (
                <span className="font-mono text-[10px] uppercase tracking-wider text-accent">
                  stale
                </span>
              )}
            </div>
            <div className="mt-2">
              <HafezBox hafez={hafez} />
            </div>
          </div>
          <TelegramColumn cat={cats.telegram} />
        </div>
      </div>
    </section>
  )
}

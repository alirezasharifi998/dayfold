import { useState } from 'react'
import ArticleReader from './ArticleReader.jsx'
import SectionHead from './SectionHead.jsx'
import { compact, dayMonth } from '../utils/format.js'

// Full-width band under the DevDesk: the day's research papers get room to
// breathe — two columns of numbered entries on desktop, one on mobile. Titles
// open the in-app reader (abstract, never the full paper); the canonical
// "Paper ↗" link stays visible on the card and inside the reader.
function PaperEntry({ it, index, onOpen }) {
  const date = dayMonth(it.published_at)
  const authors = (it.authors ?? []).filter(Boolean).join(', ')
  return (
    <article className="flex gap-3 py-3">
      <span
        dir="ltr"
        aria-hidden="true"
        className="shrink-0 pt-0.5 font-mono text-[11px] font-semibold text-accent"
      >
        {String(index + 1).padStart(2, '0')}
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-start gap-2.5">
          <h3 className="min-w-0 flex-1 text-[15px] leading-snug font-serif font-bold">
            <button
              type="button"
              onClick={onOpen}
              className="block min-w-0 w-full cursor-pointer text-start transition-colors duration-200 hover:text-accent"
            >
              {it.title}
            </button>
          </h3>
          {it.image && (
            <img
              src={it.image}
              alt=""
              loading="lazy"
              onError={(e) => {
                e.currentTarget.style.display = 'none'
              }}
              className="h-12 w-12 shrink-0 border border-rule object-cover"
            />
          )}
        </div>
        {authors && (
          <p dir="ltr" className="mt-1 truncate text-[11px] text-muted">
            {authors}
          </p>
        )}
        {it.summary && (
          <p className="mt-1.5 text-[12.5px] leading-relaxed text-muted">{it.summary}</p>
        )}
        <p className="mt-1.5 flex items-baseline gap-3 font-mono text-[10px] text-muted">
          {typeof it.upvotes === 'number' && <span dir="ltr">▲ {compact(it.upvotes)}</span>}
          {date && <span>{date}</span>}
          {it.url && (
            <a
              href={it.url}
              target="_blank"
              rel="noreferrer"
              className="uppercase tracking-wider text-accent transition-opacity duration-200 hover:opacity-80"
            >
              Paper ↗
            </a>
          )}
        </p>
      </div>
    </article>
  )
}

export default function ResearchRadar({ cat }) {
  const items = (cat?.items ?? []).slice(0, 8)
  const half = Math.ceil(items.length / 2)
  const columns = [items.slice(0, half), items.slice(half)]
  const [readerIdx, setReaderIdx] = useState(null)

  return (
    <section id="research" aria-label="Research radar" className="scroll-mt-2 border-b border-rule">
      <div className="py-3">
        <SectionHead
          title="Research Radar"
          lang={cat?.lang ?? 'en'}
          source={cat?.source}
          stale={cat?.stale}
        />
        {items.length === 0 ? (
          <p className="py-4 text-[13px] text-muted">No papers in today&apos;s edition.</p>
        ) : (
          <div
            className={`grid grid-cols-1 divide-y divide-rule ${items.length > 1 ? 'lg:grid-cols-2 lg:divide-x lg:divide-y-0' : ''}`}
          >
            {columns
              .filter((col) => col.length > 0)
              .map((col, c) => (
                <div key={c} className="lg:first:pr-4 lg:last:pl-4">
                  {col.map((it, i) => (
                    <PaperEntry
                      key={i}
                      it={it}
                      index={c * half + i}
                      onOpen={() => setReaderIdx(c * half + i)}
                    />
                  ))}
                </div>
              ))}
          </div>
        )}
      </div>
      {readerIdx !== null && items[readerIdx] && (
        <ArticleReader
          item={items[readerIdx]}
          kind="paper"
          source={cat?.source}
          fa={cat?.lang === 'fa'}
          onClose={() => setReaderIdx(null)}
        />
      )}
    </section>
  )
}

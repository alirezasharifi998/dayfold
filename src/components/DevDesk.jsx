import SectionHead from './SectionHead.jsx'
import { compact } from '../utils/format.js'

// Col 1 — trending GitHub repositories (LTR).
function OpenSourceCol({ cat }) {
  const items = (cat?.items ?? []).slice(0, 14)
  return (
    <div dir="ltr" lang="en">
      <SectionHead title="Open Source" source={cat?.source} stale={cat?.stale} />
      {items.length === 0 ? (
        <p className="py-4 text-[13px] text-muted">No repositories in today&apos;s edition.</p>
      ) : (
        <ul>
          {items.map((it, i) => (
            <li key={i} className={`py-2 ${i < items.length - 1 ? 'border-b border-rule' : ''}`}>
              <a href={it.url} target="_blank" rel="noreferrer" className="group block min-w-0">
                <span className="flex items-baseline justify-between gap-2">
                  <span className="min-w-0 truncate text-[13px] font-semibold transition-colors duration-200 group-hover:text-accent">
                    {it.title}
                  </span>
                  <span dir="ltr" className="shrink-0 font-mono text-[10px] text-muted">
                    ★ {compact(it.stars)}
                    {it.language ? ` · ${it.language}` : ''}
                  </span>
                </span>
                {it.summary && (
                  <span className="mt-0.5 block truncate text-[12px] leading-snug text-muted">
                    {it.summary}
                  </span>
                )}
              </a>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

// Col 2 — Hugging Face models (LTR): model ID, accent pipeline tag, mono stats.
function ModelsCol({ cat }) {
  const items = (cat?.items ?? []).slice(0, 14)
  return (
    <div dir="ltr" lang="en">
      <SectionHead title="New Models" source={cat?.source} stale={cat?.stale} />
      {items.length === 0 ? (
        <p className="py-4 text-[13px] text-muted">No models in today&apos;s edition.</p>
      ) : (
        <ul>
          {items.map((it, i) => (
            <li key={i} className={`py-2 ${i < items.length - 1 ? 'border-b border-rule' : ''}`}>
              <a href={it.url} target="_blank" rel="noreferrer" className="group block min-w-0">
                <span className="flex items-center justify-between gap-2">
                  <span className="min-w-0 truncate font-mono text-[12px] font-semibold transition-colors duration-200 group-hover:text-accent">
                    {it.title}
                  </span>
                  {it.summary && (
                    <span className="shrink-0 border border-accent/40 px-1 py-px text-[9px] font-semibold uppercase tracking-wide text-accent">
                      {it.summary}
                    </span>
                  )}
                </span>
                <span dir="ltr" className="mt-0.5 block font-mono text-[10px] text-muted">
                  ♥ {compact(it.likes)} · ↓ {compact(it.downloads)}
                </span>
              </a>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

// Col 3 — Product Hunt / HN discoveries (LTR): title + 1–2 line summary, links out.
function DiscoveriesCol({ cat }) {
  const items = (cat?.items ?? []).slice(0, 14)
  return (
    <div dir="ltr" lang="en">
      <SectionHead title="Discoveries" source={cat?.source} stale={cat?.stale} />
      {items.length === 0 ? (
        <p className="py-4 text-[13px] text-muted">No discoveries in today&apos;s edition.</p>
      ) : (
        <ul>
          {items.map((it, i) => (
            <li key={i} className={`py-2 ${i < items.length - 1 ? 'border-b border-rule' : ''}`}>
              <a href={it.url} target="_blank" rel="noreferrer" className="group block min-w-0">
                <span className="block truncate text-[13px] font-semibold transition-colors duration-200 group-hover:text-accent">
                  {it.title}
                </span>
                {it.summary && (
                  <span className="mt-0.5 block text-[12px] leading-snug text-muted line-clamp-2">
                    {it.summary}
                  </span>
                )}
              </a>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

// Middle band: double hairline above, three dense columns split by 1px rules.
export default function DevDesk({ categories = {} }) {
  return (
    <section id="dev-desk" aria-label="Dev and discovery desk" className="scroll-mt-2">
      <div className="h-[3px] border-y border-rule" aria-hidden="true" />
      <div className="grid grid-cols-1 divide-y divide-rule border-b border-rule lg:grid-cols-3 lg:divide-x lg:divide-y-0">
        <div className="py-3 lg:px-4 lg:first:pl-0 lg:last:pr-0">
          <OpenSourceCol cat={categories.open_source} />
        </div>
        <div className="py-3 lg:px-4 lg:first:pl-0 lg:last:pr-0">
          <ModelsCol cat={categories.new_models} />
        </div>
        <div className="py-3 lg:px-4 lg:first:pl-0 lg:last:pr-0">
          <DiscoveriesCol cat={categories.discoveries} />
        </div>
      </div>
    </section>
  )
}

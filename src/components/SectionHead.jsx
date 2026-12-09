// Shared section kicker: bold title, hairline underneath, mono source tag.
// English column heads render as small-caps sans; Persian heads as bold Vazirmatn
// with an optional LTR mono subtitle (AGENTS.md §4 bilingual isolation).
// start/end are optional nav buttons for the row's two ends (start = first in DOM,
// i.e. the right edge in RTL); absent for every section except TelegramColumn.
export default function SectionHead({ title, subtitle, lang = 'en', source, stale, start, end }) {
  const fa = lang === 'fa'
  const head = (
    <h2
      dir={fa ? 'rtl' : 'ltr'}
      className={
        fa
          ? 'font-persian text-[15px] font-bold leading-snug'
          : 'text-[11px] font-semibold uppercase tracking-widest'
      }
    >
      {title}
      {subtitle && (
        <span
          dir="ltr"
          className={
            fa
              ? 'me-2 font-mono text-[10px] font-normal uppercase tracking-widest text-muted'
              : 'ml-2 font-mono text-[10px] font-normal text-muted'
          }
        >
          {subtitle}
        </span>
      )}
    </h2>
  )
  const meta = (
    <span className="flex shrink-0 items-baseline gap-2 font-mono text-[10px] text-muted">
      {source && <span>{source}</span>}
      {stale && <span className="uppercase text-accent">stale</span>}
    </span>
  )
  if (!start && !end) {
    return (
      <div className="flex items-baseline justify-between gap-2 border-b border-rule pb-1.5">
        {head}
        {meta}
      </div>
    )
  }
  return (
    <div className="flex items-center justify-between gap-2 border-b border-rule pb-1.5">
      <div className="flex min-w-0 items-center gap-1.5">
        {start}
        {head}
      </div>
      <div className="flex shrink-0 items-center gap-1.5">
        {meta}
        {end}
      </div>
    </div>
  )
}

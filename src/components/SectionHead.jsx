// Shared section kicker: bold title, hairline underneath, mono source tag.
// English column heads render as small-caps sans; Persian heads as bold Vazirmatn
// with an optional LTR mono subtitle (AGENTS.md §4 bilingual isolation).
export default function SectionHead({ title, subtitle, lang = 'en', source, stale }) {
  const fa = lang === 'fa'
  return (
    <div className="flex items-baseline justify-between gap-2 border-b border-rule pb-1.5">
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
      <span className="flex shrink-0 items-baseline gap-2 font-mono text-[10px] text-muted">
        {source && <span>{source}</span>}
        {stale && <span className="uppercase text-accent">stale</span>}
      </span>
    </div>
  )
}

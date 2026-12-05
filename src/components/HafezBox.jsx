import { useState } from 'react'

// Daily Hafez box content (RTL, Vazirmatn): ghazal title, couplets rendered as
// two-column hemistich pairs, collapsed to the first two couplets by default.
export default function HafezBox({ hafez }) {
  const [full, setFull] = useState(false)
  const item = hafez?.item
  const verses = item?.verses ?? []
  // Ganjoor delivers hemistichs; two consecutive entries form one couplet.
  const couplets = []
  for (let i = 0; i < verses.length; i += 2) couplets.push([verses[i], verses[i + 1] ?? ''])
  const shown = full ? couplets : couplets.slice(0, 2)

  return (
    <div dir="rtl" lang="fa" className="font-persian">
      {item?.title && <p className="text-[13px] font-bold leading-snug">{item.title}</p>}
      {couplets.length > 0 ? (
        <div className="mt-2 space-y-1.5 text-[13px] leading-relaxed">
          {shown.map(([a, b], i) => (
            <div key={i} className="grid grid-cols-2 gap-x-4">
              <span>{a}</span>
              <span>{b}</span>
            </div>
          ))}
        </div>
      ) : (
        <p className="mt-2 text-[13px] text-muted">امروز غزلی ثبت نشده است.</p>
      )}
      <div className="mt-2 flex items-center justify-between gap-3 text-[11px]">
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

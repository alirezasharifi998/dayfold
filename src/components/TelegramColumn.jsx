import { useState } from 'react'
import SectionHead from './SectionHead.jsx'
import { faTime } from '../utils/format.js'

const wireFont = (fa) => (fa ? 'font-persian font-semibold' : 'font-sans font-semibold')

// Inline SVG chevron: text punctuation like ‹ › gets bidi-mirrored inside the
// RTL column, SVG paths do not.
function Chevron({ pointingRight }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="h-3.5 w-3.5"
    >
      <path d={pointingRight ? 'm9 6 6 6-6 6' : 'm15 6-6 6 6 6'} />
    </svg>
  )
}

function NavButton({ pointingRight, label, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      className="shrink-0 border border-rule p-1 text-muted transition-colors duration-200 hover:text-accent"
    >
      <Chevron pointingRight={pointingRight} />
    </button>
  )
}

// Telegram dispatches (RTL) with a channel switcher; channel order matches the
// pipeline's TELEGRAM_CHANNELS config. Column is RTL, so the right arrow is
// "previous" and the left arrow "next"; navigation wraps around.
export default function TelegramColumn({ cat }) {
  const fa = cat?.lang === 'fa'
  const channels = Array.isArray(cat?.channels) ? cat.channels.filter(Boolean) : []
  const [idx, setIdx] = useState(0)
  const count = channels.length
  // A data refresh can shrink the channel list below the stored index.
  const active = count ? Math.min(idx, count - 1) : 0
  const channel = channels[active]
  const items = (channel?.items ?? []).slice(0, 12)
  const canNav = count > 1

  const head = channel ? (
    <SectionHead
      title={`${channel.title} در تلگرام`}
      lang={fa ? 'fa' : 'en'}
      source={channel.username}
      stale={channel.stale}
      start={
        canNav ? (
          <NavButton
            pointingRight
            label="کانال قبلی"
            onClick={() => setIdx((i) => (Math.min(i, count - 1) - 1 + count) % count)}
          />
        ) : null
      }
      end={
        canNav ? (
          <NavButton
            label="کانال بعدی"
            onClick={() => setIdx((i) => (Math.min(i, count - 1) + 1) % count)}
          />
        ) : null
      }
    />
  ) : (
    <SectionHead
      title={fa ? 'تلگرام' : 'Telegram'}
      lang={fa ? 'fa' : 'en'}
      source={cat?.source}
      stale={cat?.stale}
    />
  )

  return (
    <div dir={fa ? 'rtl' : 'ltr'} lang={fa ? 'fa' : 'en'} className="pt-3">
      {head}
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

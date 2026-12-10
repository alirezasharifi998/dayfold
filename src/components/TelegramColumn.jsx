import { useState } from 'react'
import Expandable from './Expandable.jsx'
import SectionHead from './SectionHead.jsx'
import { faTime } from '../utils/format.js'

const wireFont = (fa) => (fa ? 'font-persian font-semibold' : 'font-sans font-semibold')

// Inline SVG chevron: text punctuation like ‹ › gets bidi-mirrored inside the
// RTL column, SVG paths do not.
const CHEVRON_PATHS = {
  right: 'm9 6 6 6-6 6',
  left: 'm15 6-6 6 6 6',
  down: 'm6 9 6 6 6-6',
  up: 'm6 15 6-6 6 6',
}

function Chevron({ direction }) {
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
      <path d={CHEVRON_PATHS[direction]} />
    </svg>
  )
}

function NavButton({ direction, label, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      className="shrink-0 border border-rule p-1 text-muted transition-colors duration-200 hover:text-accent"
    >
      <Chevron direction={direction} />
    </button>
  )
}

// One dispatch. Collapsed: compact preview (thumbnail, clamped title, time).
// Expanded: the complete post text plus a standalone link to the original;
// body falls back to summary because older cached editions predate full_text.
function TelegramCard({ item, expanded, onToggle, isLast, fa }) {
  const time = faTime(item.published_at)
  const body = item.full_text ?? item.summary ?? ''
  return (
    <li className={`py-2 ${isLast ? '' : 'border-b border-rule'}`}>
      <Expandable
        expanded={expanded}
        onToggle={onToggle}
        className="group flex flex-col gap-2"
      >
        {!expanded ? (
          <div className="flex gap-2.5">
            {item.image && (
              <img
                src={item.image}
                alt=""
                loading="lazy"
                className="h-12 w-12 shrink-0 border border-rule object-cover"
              />
            )}
            <span className="min-w-0 flex-1">
              <span
                dir="auto"
                className={`block text-[12.5px] leading-snug transition-colors duration-200 group-hover:text-accent line-clamp-2 ${wireFont(fa)}`}
              >
                {item.title}
              </span>
              {time && (
                <span className="mt-0.5 block font-mono text-[10px] text-muted">{time}</span>
              )}
            </span>
            <Chevron direction="down" />
          </div>
        ) : (
          <>
            {item.image && (
              <img
                src={item.image}
                alt=""
                loading="lazy"
                className="aspect-[16/10] w-full border border-rule object-cover"
              />
            )}
            {body && (
              <p
                dir="auto"
                className="whitespace-pre-line font-persian text-[12.5px] leading-relaxed"
              >
                {body}
              </p>
            )}
            <div className="flex items-center justify-between border-t border-rule pt-1.5">
              <span className="flex items-center gap-2">
                <Chevron direction="up" />
                {time && (
                  <span className="font-mono text-[10px] text-muted">{time}</span>
                )}
              </span>
              {item.url && (
                <a
                  href={item.url}
                  target="_blank"
                  rel="noreferrer"
                  className="border border-rule px-1.5 py-0.5 font-mono text-[10px] text-muted transition-colors duration-200 hover:text-accent"
                >
                  مشاهده در تلگرام
                </a>
              )}
            </div>
          </>
        )}
      </Expandable>
    </li>
  )
}

// Telegram dispatches (RTL) with a channel switcher; channel order matches the
// pipeline's TELEGRAM_CHANNELS config. Column is RTL, so the right arrow is
// "previous" and the left arrow "next"; navigation wraps around. One dispatch
// is expanded at a time to keep the column compact.
export default function TelegramColumn({ cat }) {
  const fa = cat?.lang === 'fa'
  const channels = Array.isArray(cat?.channels) ? cat.channels.filter(Boolean) : []
  const [idx, setIdx] = useState(0)
  const [openIdx, setOpenIdx] = useState(null)
  const count = channels.length
  // A data refresh can shrink the channel list below the stored index.
  const active = count ? Math.min(idx, count - 1) : 0
  const channel = channels[active]
  const items = (channel?.items ?? []).slice(0, 12)
  const canNav = count > 1

  const go = (delta) => {
    setIdx((i) => (Math.min(i, count - 1) + delta + count) % count)
    setOpenIdx(null)
  }

  const head = channel ? (
    <SectionHead
      title={`${channel.title} در تلگرام`}
      lang={fa ? 'fa' : 'en'}
      source={channel.username}
      stale={channel.stale}
      start={
        canNav ? (
          <NavButton direction="right" label="کانال قبلی" onClick={() => go(-1)} />
        ) : null
      }
      end={
        canNav ? <NavButton direction="left" label="کانال بعدی" onClick={() => go(1)} /> : null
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
          {items.map((it, i) => (
            <TelegramCard
              key={i}
              item={it}
              expanded={openIdx === i}
              onToggle={() => setOpenIdx(openIdx === i ? null : i)}
              isLast={i === items.length - 1}
              fa={fa}
            />
          ))}
        </ul>
      )}
    </div>
  )
}

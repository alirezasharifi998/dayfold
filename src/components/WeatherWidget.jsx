import { useEffect, useState } from 'react'

const CITIES = [
  { id: 'tehran', name: 'Tehran', lat: 35.6892, lon: 51.389 },
  { id: 'mashhad', name: 'Mashhad', lat: 36.2972, lon: 59.6067 },
  { id: 'isfahan', name: 'Isfahan', lat: 32.6546, lon: 51.668 },
  { id: 'shiraz', name: 'Shiraz', lat: 29.5918, lon: 52.5837 },
]

const CACHE_TTL = 30 * 60 * 1000
const CACHE_PREFIX = 'dayfold:weather:'

const WMO = {
  0: 'Clear sky',
  1: 'Mainly clear',
  2: 'Partly cloudy',
  3: 'Overcast',
  45: 'Fog',
  48: 'Rime fog',
  51: 'Light drizzle',
  53: 'Drizzle',
  55: 'Heavy drizzle',
  56: 'Freezing drizzle',
  57: 'Freezing drizzle',
  61: 'Light rain',
  63: 'Rain',
  65: 'Heavy rain',
  66: 'Freezing rain',
  67: 'Freezing rain',
  71: 'Light snow',
  73: 'Snow',
  75: 'Heavy snow',
  77: 'Snow grains',
  80: 'Light showers',
  81: 'Showers',
  82: 'Heavy showers',
  85: 'Snow showers',
  86: 'Snow showers',
  95: 'Thunderstorm',
  96: 'Thunderstorm, hail',
  99: 'Thunderstorm, hail',
}

function readCache(id) {
  try {
    const entry = JSON.parse(localStorage.getItem(CACHE_PREFIX + id))
    if (entry && Date.now() - entry.t < CACHE_TTL) return entry.data
  } catch {
    /* corrupted or missing cache entry */
  }
  return null
}

function writeCache(id, data) {
  try {
    localStorage.setItem(CACHE_PREFIX + id, JSON.stringify({ t: Date.now(), data }))
  } catch {
    /* storage unavailable (private mode) */
  }
}

// Compact masthead "ear": city dropdown, large mono temperature, condition, wind.
// The select itself carries the city name, so no duplicate city title is rendered.
export default function WeatherWidget() {
  const [cityId, setCityId] = useState('tehran')
  const [geoCity, setGeoCity] = useState(null)
  const [weather, setWeather] = useState(null)
  const [status, setStatus] = useState('loading')

  const geoSupported = typeof navigator !== 'undefined' && Boolean(navigator.geolocation)
  const city = cityId === 'geo' ? geoCity : CITIES.find((c) => c.id === cityId)
  const locating = cityId === 'geo' && !geoCity

  useEffect(() => {
    if (locating || !city) return
    const cached = readCache(city.id)
    if (cached) {
      setWeather(cached)
      setStatus('ready')
      return
    }
    let cancelled = false
    setStatus('loading')
    fetch(
      `https://api.open-meteo.com/v1/forecast?latitude=${city.lat}&longitude=${city.lon}&current_weather=true`,
    )
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => {
        if (cancelled) return
        // Open-Meteo error payloads (quota, bad coords) must not render as "ready"
        if (!data?.current_weather) throw new Error('Malformed weather payload')
        writeCache(city.id, data)
        setWeather(data)
        setStatus('ready')
      })
      .catch(() => {
        if (!cancelled) setStatus('error')
      })
    return () => {
      cancelled = true
    }
  }, [city, locating])

  function pickCity({ target: { value } }) {
    setCityId(value)
    if (value === 'geo' && !geoCity) {
      navigator.geolocation.getCurrentPosition(
        ({ coords }) =>
          setGeoCity({
            id: `geo:${coords.latitude.toFixed(2)}:${coords.longitude.toFixed(2)}`,
            name: 'My location',
            lat: coords.latitude,
            lon: coords.longitude,
          }),
        () => setCityId('tehran'),
        { timeout: 10000 },
      )
    }
  }

  const current = weather?.current_weather

  return (
    <div>
      <div className="flex items-center justify-between gap-2">
        <label className="sr-only" htmlFor="weather-city">
          Choose city
        </label>
        <select
          id="weather-city"
          value={cityId}
          onChange={pickCity}
          className="border border-rule bg-paper px-1.5 py-0.5 font-sans text-[11px] text-ink"
        >
          {CITIES.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
          {geoSupported && <option value="geo">My location</option>}
        </select>
      </div>

      <div className="mt-2 font-mono">
        {status === 'loading' && <span className="text-xs text-muted">Loading weather…</span>}
        {status === 'error' && <span className="text-xs text-muted">Weather unavailable.</span>}
        {status === 'ready' && current && (
          <>
            <div className="flex items-end gap-2">
              <span className="text-[40px] font-medium leading-none tracking-tight">
                {Math.round(current.temperature)}°
              </span>
              <span className="pb-0.5 text-[11px] leading-tight text-muted">
                {WMO[current.weathercode] ?? '—'}
              </span>
            </div>
            <p className="mt-1.5 text-[11px] text-muted">
              Wind {Math.round(current.windspeed)} km/h
            </p>
          </>
        )}
      </div>
    </div>
  )
}

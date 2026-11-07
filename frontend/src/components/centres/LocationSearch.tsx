import { useEffect, useRef, useState } from 'react'
import { Search, Navigation, Loader2 } from 'lucide-react'
import api from '../../services/api'

interface Hit { display_name: string; lat: number; lon: number }
interface Props { onPick: (lat: number, lon: number, label: string) => void; onLocate: () => void; locating: boolean }

export default function LocationSearch({ onPick, onLocate, locating }: Props) {
  const [q, setQ] = useState('')
  const [hits, setHits] = useState<Hit[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const picked = useRef(false)

  useEffect(() => {
    if (picked.current) { picked.current = false; return }
    if (q.trim().length < 3) { setHits([]); return }
    const t = setTimeout(() => {
      setBusy(true); setError('')
      api.get(`/places/geocode?q=${encodeURIComponent(q.trim())}`).then(r => setHits(r.data.data || []))
        .catch(e => setError(e?.response?.data?.message || 'Location search failed.')).finally(() => setBusy(false))
    }, 700) // Nominatim allows ~1 request/second
    return () => clearTimeout(t)
  }, [q])

  return (
    <div className="flex flex-wrap gap-2 items-start">
      <div className="relative flex-1 min-w-56">
        <Search size={16} className="absolute left-3 top-3 text-gray-400" />
        <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search a city, area or address in India (e.g. Bhayandar East, Mumbai)" className="input-field pl-9" />
        {busy && <Loader2 size={16} className="absolute right-3 top-3 animate-spin text-gray-400" />}
        {hits.length > 0 && (
          <ul className="absolute z-[1000] mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg max-h-64 overflow-y-auto">
            {hits.map(h => (
              <li key={`${h.lat},${h.lon}`}>
                <button onClick={() => { onPick(h.lat, h.lon, h.display_name); setHits([]); picked.current = true; setQ(h.display_name.split(',')[0]) }} className="w-full text-left px-3 py-2 text-sm hover:bg-green-50">{h.display_name}</button>
              </li>
            ))}
          </ul>
        )}
        {error && <p className="text-xs text-red-600 mt-1">{error}</p>}
      </div>
      <button onClick={onLocate} disabled={locating} className="btn-secondary"><Navigation size={16} />{locating ? 'Locating...' : 'Use my location'}</button>
    </div>
  )
}

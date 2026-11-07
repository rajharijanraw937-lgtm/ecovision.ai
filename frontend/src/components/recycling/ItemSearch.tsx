import { useEffect, useRef, useState } from 'react'
import { Search, Loader2 } from 'lucide-react'
import api from '../../services/api'

export interface ItemHit { item: string; category: string; category_display: string; note: string }

export default function ItemSearch({ onPick }: { onPick: (hit: ItemHit) => void }) {
  const [q, setQ] = useState('')
  const [hits, setHits] = useState<ItemHit[] | null>(null)
  const [busy, setBusy] = useState(false)
  const picked = useRef(false)

  useEffect(() => {
    if (picked.current) { picked.current = false; return }
    if (q.trim().length < 2) { setHits(null); return }
    const t = setTimeout(() => {
      setBusy(true)
      api.get(`/recycling/search?q=${encodeURIComponent(q.trim())}`).then(r => setHits(r.data.data)).catch(() => setHits([])).finally(() => setBusy(false))
    }, 300)
    return () => clearTimeout(t)
  }, [q])

  return (
    <div className="relative">
      <Search size={16} className="absolute left-3 top-3 text-gray-400" />
      <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search an item: plastic bottle, pizza box, battery, newspaper, old phone..." className="input-field pl-9" />
      {busy && <Loader2 size={16} className="absolute right-3 top-3 animate-spin text-gray-400" />}
      {hits && (
        <div className="absolute z-20 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg max-h-72 overflow-y-auto">
          {hits.length === 0 ? <p className="p-3 text-sm text-gray-500">No match for "{q}". Try a simpler word (e.g. "bottle", "box").</p>
            : hits.map(h => (
              <button key={`${h.item}-${h.category}`} onClick={() => { onPick(h); setHits(null); picked.current = true; setQ(h.item) }} className="w-full text-left px-3 py-2 hover:bg-green-50 border-b border-gray-50 last:border-0">
                <span className="text-sm font-medium text-gray-900 capitalize">{h.item}</span>
                <span className="badge bg-green-100 text-green-700 ml-2">{h.category_display}</span>
                {h.note && <p className="text-xs text-gray-500">{h.note}</p>}
              </button>
            ))}
        </div>
      )}
    </div>
  )
}

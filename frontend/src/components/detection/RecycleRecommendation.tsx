import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Trash2, MapPin, Navigation, ShieldCheck } from 'lucide-react'
import api from '../../services/api'
import { BINS } from '../myrecycling/options'
import { MATERIAL_MAP, Place, directionsUrl } from '../centres/placeTypes'

const MUMBAI = { lat: 19.076, lon: 72.8777 }  // same default as the Recycling Centres page

/** After a confident detection: which bin, and which nearby centres accept this material (live search, nothing invented). */
export default function RecycleRecommendation({ category }: { category: string }) {
  const bin = BINS[category]
  const smart = MATERIAL_MAP[category]
  const [places, setPlaces] = useState<Place[] | null>(null)
  const [note, setNote] = useState('')
  useEffect(() => {
    if (!smart) return
    const ctrl = new AbortController()
    api.get(`/places/nearby?lat=${MUMBAI.lat}&lon=${MUMBAI.lon}&radius_km=10&type=${smart.filter}`, { timeout: 150000, signal: ctrl.signal })
      .then(r => { setPlaces(r.data.data.places.slice(0, 3)); setNote(r.data.data.warning || '') })
      .catch(() => { if (!ctrl.signal.aborted) { setPlaces([]); setNote('Could not reach the map service right now.') } })
    return () => ctrl.abort()
  }, [category])

  const accepted = !!places?.length && !/general recycling centres/.test(note)  // server widened to non-matching places
  return (
    <div className="card" aria-label="Smart recycling recommendation">
      <h3 className="font-semibold text-gray-900 mb-3">Smart recycling recommendation</h3>
      {bin && <div className="flex items-start gap-3 mb-4">
        <span className={`w-10 h-10 rounded-lg ${bin.cls} text-white flex items-center justify-center shrink-0`}><Trash2 size={20} /></span>
        <div><p className="font-semibold text-gray-900">{bin.bin}</p><p className="text-sm text-gray-600">{bin.note}</p>
          <p className="text-xs text-gray-400 mt-0.5">Per India's Solid Waste Management Rules 2016; bin colours can vary by municipality.</p></div>
      </div>}
      {!bin && smart?.hint && <p className="text-sm text-gray-600 mb-3">{smart.hint}</p>}
      <a href="#how-to-recycle" className="text-sm text-green-700 font-semibold hover:underline inline-block mb-3">How to recycle it — step by step ↓</a>
      <p className="text-sm font-semibold text-gray-800 flex items-center gap-1"><MapPin size={15} />Nearby places for {smart?.label || category} (around Mumbai, 10 km)</p>
      {places === null ? <p className="text-sm text-gray-500 mt-2">Searching OpenStreetMap…</p>
        : places.length === 0 ? <p className="text-sm text-amber-700 mt-2">Accepted nearby: none found within 25 km. {note}</p>
        : <>
          <p className={`text-sm font-semibold mt-2 ${accepted ? 'text-green-700' : 'text-amber-700'}`}>{accepted
            ? `Accepted nearby: yes — ${places.length} place(s) listed for ${smart?.label || category}.`
            : `Accepted nearby: not confirmed — no nearby place is listed for ${smart?.label || category}; these are general recycling points, call before you go.`}</p>
          {note && <p className="text-xs text-gray-500 mt-1">{note}</p>}
          <ul className="mt-2 divide-y divide-gray-100">{places.map(p => (
            <li key={p.id} className="py-2 flex items-center gap-2 text-sm">
              <span className="flex-1"><span className="font-medium">{p.name}</span> <span className="text-gray-500">· {p.distance_km} km</span>
                {p.verified && <span className="ml-1 inline-flex items-center gap-0.5 text-xs text-green-700"><ShieldCheck size={12} />verified</span>}</span>
              <a href={directionsUrl(p)} target="_blank" rel="noreferrer" className="text-green-700 font-semibold inline-flex items-center gap-1 hover:underline"><Navigation size={14} />Directions</a>
            </li>))}</ul>
        </>}
      <Link to={`/dashboard/centres?material=${category}`} className="text-sm text-green-700 font-semibold hover:underline inline-block mt-2">See all on the map (use your location) →</Link>
    </div>
  )
}

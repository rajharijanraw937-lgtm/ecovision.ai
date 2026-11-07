import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { MapPin, Sparkles, List, Map as MapIcon, AlertTriangle, PlusCircle } from 'lucide-react'
import api from '../services/api'
import { locateUser } from '../utils/locate'
import PageHeader from '../components/shared/PageHeader'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import LocationSearch from '../components/centres/LocationSearch'
import PlaceCard from '../components/centres/PlaceCard'
import PlacesMap from '../components/centres/PlacesMap'
import SuggestPlace from '../components/centres/SuggestPlace'
import { Place, FILTERS, FilterKey, MATERIAL_MAP } from '../components/centres/placeTypes'

export default function RecyclingCentres() {
  const [params] = useSearchParams()
  const smart = MATERIAL_MAP[params.get('material') || '']
  const [filter, setFilter] = useState<FilterKey>(smart?.filter || 'all')
  const [radius, setRadius] = useState(5)
  const [shownKm, setShownKm] = useState(5)  // server may widen an empty search
  const [origin, setOrigin] = useState<{ lat: number; lon: number; label: string } | null>({ lat: 19.076, lon: 72.8777, label: 'Mumbai' })  // default city; Use my location / search replaces it
  const [isUserLoc, setIsUserLoc] = useState(false)
  const [places, setPlaces] = useState<Place[]>([])
  const [loading, setLoading] = useState(false)
  const [locating, setLocating] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [sourceNote, setSourceNote] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const [mobileView, setMobileView] = useState<'list' | 'map'>('list')
  const [suggesting, setSuggesting] = useState(false)
  const [picking, setPicking] = useState(false)
  const [pin, setPin] = useState<{ lat: number; lon: number } | null>(null)
  const startPick = () => {
    setPicking(true); setMobileView('map'); setNotice('Click the exact location of the place on the map.')
    document.querySelector('.leaflet-container')?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }

  const locate = () => {
    setLocating(true); setError('')
    locateUser()
      .then(l => { setOrigin({ lat: l.lat, lon: l.lon, label: l.label }); setIsUserLoc(true) })
      .catch(e => setError(e.message))
      .finally(() => setLocating(false))
  }
  useEffect(() => { if (smart) locate() }, [])

  useEffect(() => {
    if (!origin) return
    setLoading(true); setError(''); setNotice(''); setSelected(null)
    const ctrl = new AbortController()  // a newer search (location / filter / radius change) cancels this one
    api.get(`/places/nearby?lat=${origin.lat}&lon=${origin.lon}&radius_km=${radius}&type=${filter}`, { timeout: 150000, signal: ctrl.signal })
      .then(r => { setPlaces(r.data.data.places); setShownKm(r.data.data.radius_km ?? radius); setSourceNote(r.data.data.providers?.google_places ? '; places data © Google Maps' : '. Google Places: not configured (optional — admin adds GOOGLE_PLACES_API_KEY)'); setNotice(r.data.data.warning || (r.data.data.places.length ? '' : r.data.message)) })
      .catch(e => { if (ctrl.signal.aborted) return; setPlaces([]); setError(e?.response?.data?.message || 'Could not load nearby facilities. Please try again.') })
      .finally(() => { if (!ctrl.signal.aborted) setLoading(false) })
    return () => ctrl.abort()
  }, [origin, radius, filter])

  return (
    <div>
      <PageHeader title="Find Recycling Shops Near You" subtitle="Recycling centres, scrap dealers, e-waste and collection points"
        action={<button onClick={() => setSuggesting(v => !v)} className="btn-secondary text-sm"><PlusCircle size={16} />Suggest a place</button>} />
      {suggesting && <div className="mb-4"><SuggestPlace pin={pin} onClose={() => { setSuggesting(false); setPicking(false); setPin(null) }} onPickMode={startPick} onPin={(lat, lon) => { setPin({ lat, lon }); setPicking(false); setNotice('Address found and marked on the map. Click "Pick on map" to adjust it.') }} /></div>}
      {smart && (
        <div className="flex items-start gap-2 bg-green-50 border border-green-200 rounded-lg p-3 mb-4 text-sm text-green-800">
          <Sparkles size={16} className="mt-0.5" /><div><strong>Showing facilities for: {smart.label} (detected by AI)</strong>{smart.hint && <p>{smart.hint}</p>}</div>
        </div>
      )}
      <div className="card mb-4 space-y-3">
        <LocationSearch onPick={(lat, lon, label) => { setError(''); setOrigin({ lat, lon, label: label.split(',').slice(0, 2).join(',') }); setIsUserLoc(false) }} onLocate={locate} locating={locating} />
        <div className="flex flex-wrap gap-2 items-center">
          {FILTERS.map(f => <button key={f.key} onClick={() => setFilter(f.key)} className={`px-3 py-1.5 rounded-full text-xs font-medium ${filter === f.key ? 'bg-green-700 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}`}>{f.label}</button>)}
          <select value={radius} onChange={e => setRadius(Number(e.target.value))} className="input-field w-28 py-1.5 ml-auto">{[2, 5, 10, 25].map(r => <option key={r} value={r}>{r} km</option>)}</select>
        </div>
      </div>
      {error && <div className="flex items-start gap-2 bg-red-50 text-red-700 rounded-lg p-3 text-sm mb-4"><AlertTriangle size={16} className="mt-0.5" />{error}</div>}
      {notice && <div className="bg-yellow-50 text-yellow-800 rounded-lg p-3 text-sm mb-4">{notice}</div>}
      {!origin ? (
        <div className="card text-center py-14 text-gray-500"><MapPin size={40} className="mx-auto mb-3 opacity-30" />Use your location or search a city/area to find recycling facilities near you.</div>
      ) : (
        <>
          <div className="flex lg:hidden gap-2 mb-3">
            {(['list', 'map'] as const).map(v => <button key={v} onClick={() => setMobileView(v)} className={`flex-1 py-2 rounded-lg text-sm flex items-center justify-center gap-1 ${mobileView === v ? 'bg-green-700 text-white' : 'bg-white border'}`}>{v === 'list' ? <List size={15} /> : <MapIcon size={15} />}{v === 'list' ? 'List' : 'Map'}</button>)}
          </div>
          <div className="grid lg:grid-cols-5 gap-4">
            <div className={`lg:col-span-3 ${mobileView === 'map' ? '' : 'hidden lg:block'}`}>
              <PlacesMap center={[origin.lat, origin.lon]} user={isUserLoc ? [origin.lat, origin.lon] : null} places={places} selectedId={selected} onSelect={id => { setSelected(id); setMobileView('list') }}
                picking={picking} pin={pin} onPick={(lat, lon) => { setPin({ lat, lon }); setPicking(false); setNotice('Location set. Finish the suggestion form above.') }} />
            </div>
            <div className={`lg:col-span-2 lg:max-h-[620px] lg:overflow-y-auto space-y-3 pr-1 ${mobileView === 'list' ? '' : 'hidden lg:block'}`}>
              <p className="text-xs text-gray-500">{loading ? 'Searching OpenStreetMap (public map servers can take up to 1–2 minutes)...' : `${places.length} place${places.length === 1 ? '' : 's'} within ${shownKm} km of ${origin.label}`}</p>
              {loading ? <div className="flex justify-center py-10"><LoadingSpinner /></div> : places.map(p => <PlaceCard key={p.id} place={p} active={selected === p.id} onSelect={() => { setSelected(p.id); setMobileView('map') }} />)}
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-3">Map data © OpenStreetMap contributors (ODbL){sourceNote}. Community-mapped places are unverified — call ahead before visiting. Missing a kabadiwala? Use “Suggest a place”.</p>
        </>
      )}
    </div>
  )
}

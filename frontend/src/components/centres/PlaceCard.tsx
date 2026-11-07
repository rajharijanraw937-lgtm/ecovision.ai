import { MapPin, Phone, Clock, Navigation, ExternalLink, ShieldCheck, Star } from 'lucide-react'
import { Place, TYPE_LABEL, directionsUrl } from './placeTypes'

interface Props { place: Place; active: boolean; onSelect: () => void }

export default function PlaceCard({ place: p, active, onSelect }: Props) {
  return (
    <div onClick={onSelect} className={`card p-4 cursor-pointer transition-all ${active ? 'ring-2 ring-green-500' : 'hover:shadow-md'}`}>
      <div className="flex items-start justify-between gap-2">
        <div>
          <h3 className="font-semibold text-gray-900 text-sm">{p.name}</h3>
          {p.name_missing && <p className="text-[11px] text-gray-400">Unnamed in OpenStreetMap</p>}
        </div>
        <span className="text-sm font-semibold text-green-700 whitespace-nowrap">{p.distance_km} km</span>
      </div>
      <div className="flex flex-wrap gap-1.5 mt-2">
        <span className="badge bg-blue-50 text-blue-700">{TYPE_LABEL[p.facility_type] || p.facility_type}</span>
        {p.verified ? <span className="badge bg-green-100 text-green-700 gap-1"><ShieldCheck size={11} />{p.source === 'EcoVision admin' ? 'EcoVision verified' : p.source}</span>
          : <span className="badge bg-gray-100 text-gray-600">{p.source} · unverified</span>}
      </div>
      <div className="text-xs text-gray-600 mt-2 space-y-1">
        <p className="flex items-start gap-1.5"><MapPin size={13} className="mt-0.5 flex-shrink-0" />{p.address || 'Address not listed'}</p>
        <p className="flex items-center gap-1.5"><Clock size={13} />{p.opening_hours || 'Hours not listed'}</p>
        <p className="flex items-center gap-1.5"><Phone size={13} />{p.phone || 'Phone not listed'}</p>
        {p.rating != null ? <p className="flex items-center gap-1.5"><Star size={13} className="text-yellow-500" />{p.rating} ({p.rating_count ?? 0} Google reviews)</p>
          : <p className="flex items-center gap-1.5 text-gray-400"><Star size={13} />{p.source === 'Google Maps' ? 'No ratings yet' : 'Ratings not available from this source'}</p>}
      </div>
      {p.accepted_materials.length > 0 && (
        <div className="flex flex-wrap gap-1 mt-2">{p.accepted_materials.map(m => <span key={m} className="badge bg-green-50 text-green-700 capitalize">{m.replace(/_/g, ' ')}</span>)}</div>
      )}
      <div className="flex flex-wrap gap-2 mt-3" onClick={e => e.stopPropagation()}>
        <a href={directionsUrl(p)} target="_blank" rel="noopener noreferrer" className="btn-primary text-xs py-1.5 px-3"><Navigation size={13} />Get Directions</a>
        {p.phone && <a href={`tel:${p.phone.split(/[;,]/)[0].trim()}`} className="btn-secondary text-xs py-1.5 px-3"><Phone size={13} />Call</a>}
        {p.osm_url && <a href={p.osm_url} target="_blank" rel="noopener noreferrer" className="text-xs text-green-700 hover:underline flex items-center gap-1"><ExternalLink size={12} />{p.source === 'Google Maps' ? 'View on Google Maps' : 'View on OpenStreetMap'}</a>}
      </div>
    </div>
  )
}

import { useEffect, useRef } from 'react'
import { MapContainer, TileLayer, Marker, Popup, CircleMarker, useMap, useMapEvents } from 'react-leaflet'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'
import { Place, directionsUrl } from './placeTypes'

delete (L.Icon.Default.prototype as unknown as Record<string, unknown>)._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,  // bundled locally: no runtime dependency on a CDN
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
})

interface Props {
  center: [number, number]; user: [number, number] | null; places: Place[]; selectedId: string | null; onSelect: (id: string) => void
  picking?: boolean; pin?: { lat: number; lon: number } | null; onPick?: (lat: number, lon: number) => void
}

function ClickToPick({ onPick }: { onPick: (lat: number, lon: number) => void }) {
  useMapEvents({ click: e => onPick(e.latlng.lat, e.latlng.lng) })
  return null
}

function FlyTo({ target }: { target: [number, number] }) {
  const map = useMap()
  const go = () => {
    map.invalidateSize()
    if (!map.getSize().x) return  // hidden (mobile List tab): Leaflet can't animate a 0-size map — retried when shown
    map.flyTo(target, Math.max(map.getZoom(), 14), { duration: 0.6 })
  }
  useEffect(go, [target[0], target[1]])
  useEffect(() => {
    const ro = new ResizeObserver(() => { if (map.getSize().x === 0 || !map.getBounds().contains(target)) go() })
    ro.observe(map.getContainer())
    return () => ro.disconnect()
  }, [target[0], target[1]])
  return null
}

export default function PlacesMap({ center, user, places, selectedId, onSelect, picking, pin, onPick }: Props) {
  const markers = useRef<Record<string, L.Marker | null>>({})
  const selected = places.find(p => p.id === selectedId)
  useEffect(() => { if (selectedId) markers.current[selectedId]?.openPopup() }, [selectedId])

  return (
    <div className={`rounded-xl overflow-hidden border h-[420px] lg:h-[620px] ${picking ? 'border-green-600 ring-2 ring-green-500 cursor-crosshair' : 'border-gray-200'}`}>
      <MapContainer center={center} zoom={13} style={{ height: '100%', width: '100%' }}>
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' />
        <FlyTo target={selected ? [selected.lat, selected.lon] : pin ? [pin.lat, pin.lon] : center} />
        {picking && onPick && <ClickToPick onPick={onPick} />}
        {pin && <CircleMarker center={[pin.lat, pin.lon]} radius={10} pathOptions={{ color: '#15803d', fillColor: '#22c55e', fillOpacity: 0.8 }}><Popup>Suggested location</Popup></CircleMarker>}
        {user && <CircleMarker center={user} radius={9} pathOptions={{ color: '#1d4ed8', fillColor: '#3b82f6', fillOpacity: 0.9 }}><Popup>You are here</Popup></CircleMarker>}
        {places.map(p => (
          <Marker key={p.id} position={[p.lat, p.lon]} ref={m => { markers.current[p.id] = m }} eventHandlers={{ click: () => onSelect(p.id) }}>
            <Popup>
              <strong>{p.name}</strong><br />
              {p.address || 'Address not listed'}<br />
              {p.distance_km} km away<br />
              <a href={directionsUrl(p)} target="_blank" rel="noopener noreferrer">Get directions →</a>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  )
}

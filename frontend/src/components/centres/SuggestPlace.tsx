import { useEffect, useState } from 'react'
import { X, PlusCircle, Crosshair, Search } from 'lucide-react'
import api from '../../services/api'

interface Props { pin: { lat: number; lon: number } | null; onClose: () => void; onPickMode: () => void; onPin: (lat: number, lon: number) => void }
interface Mine { id: number; name: string; status: string; created_at: string }

export default function SuggestPlace({ pin, onClose, onPickMode, onPin }: Props) {
  const [materials, setMaterials] = useState<string[]>([])
  const [f, setF] = useState({ name: '', address: '', city: '', phone: '', opening_hours: '' })
  const [picked, setPicked] = useState<string[]>([])
  const [mine, setMine] = useState<Mine[]>([])
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)

  const loadMine = () => api.get('/places/suggestions/mine').then(r => setMine(r.data.data)).catch(() => {})
  useEffect(() => { api.get('/places/suggestions/materials').then(r => setMaterials(r.data.data)).catch(() => {}); loadMine() }, [])
  const set = (k: keyof typeof f) => (e: React.ChangeEvent<HTMLInputElement>) => setF({ ...f, [k]: e.target.value })
  const toggle = (m: string) => setPicked(p => p.includes(m) ? p.filter(x => x !== m) : [...p, m])

  const findAddress = async () => {
    const q = [f.address, f.city].filter(s => s.trim()).join(', ')
    if (!q) { setMsg({ ok: false, t: 'Type the address / landmark and city first, or use "Pick on map".' }); return }
    setBusy(true); setMsg(null)
    try {
      const hits = (await api.get('/places/geocode', { params: { q } })).data.data
      if (!hits.length) setMsg({ ok: false, t: `Could not find "${q}" in India. Try a nearby landmark or use "Pick on map".` })
      else { onPin(hits[0].lat, hits[0].lon); setMsg({ ok: true, t: `Found: ${hits[0].display_name}` }) }
    } catch { setMsg({ ok: false, t: 'Address search failed. Use "Pick on map" instead.' }) } finally { setBusy(false) }
  }

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!pin) { setMsg({ ok: false, t: 'Set the location first: "Find address on map" or "Pick on map".' }); return }
    setBusy(true); setMsg(null)
    try {
      const r = await api.post('/places/suggestions', { ...f, latitude: pin.lat, longitude: pin.lon, materials: picked })
      setMsg({ ok: true, t: r.data.message }); setF({ name: '', address: '', city: '', phone: '', opening_hours: '' }); setPicked([]); loadMine()
    } catch (x) { setMsg({ ok: false, t: (x as { response?: { data?: { message?: string } } })?.response?.data?.message || 'Could not submit.' }) } finally { setBusy(false) }
  }

  return (
    <div className="card border-2 border-green-200">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-gray-900 flex items-center gap-2"><PlusCircle size={18} />Suggest a missing place</h3>
        <button onClick={onClose} aria-label="Close"><X size={18} className="text-gray-500" /></button>
      </div>
      <p className="text-xs text-gray-500 mb-3">Know a kabadiwala, scrap dealer or collection point that isn't on the map? Add it — an admin checks every suggestion before it becomes public.</p>
      <form onSubmit={submit} className="space-y-2">
        <input value={f.name} onChange={set('name')} placeholder="Name of shop / centre *" className="input-field" required maxLength={200} />
        <div className="flex items-center gap-2">
          <button type="button" onClick={onPickMode} className="btn-secondary text-sm py-1.5"><Crosshair size={14} />Pick on map</button>
          <button type="button" onClick={findAddress} disabled={busy} className="btn-secondary text-sm py-1.5"><Search size={14} />Find address on map</button>
          <span className="text-xs text-gray-600">{pin ? `Location set: ${pin.lat.toFixed(5)}, ${pin.lon.toFixed(5)}` : 'No location yet *'}</span>
        </div>
        <input value={f.address} onChange={set('address')} placeholder="Address / landmark" className="input-field" />
        <div className="grid grid-cols-2 gap-2">
          <input value={f.city} onChange={set('city')} placeholder="City" className="input-field" />
          <input value={f.phone} onChange={set('phone')} placeholder="Phone (if public)" className="input-field" maxLength={20} />
        </div>
        <input value={f.opening_hours} onChange={set('opening_hours')} placeholder="Opening hours (e.g. Mon-Sat 9am-7pm)" className="input-field" />
        <p className="text-xs font-medium text-gray-700">Accepted materials *</p>
        <div className="flex flex-wrap gap-1.5">
          {materials.map(m => <button type="button" key={m} onClick={() => toggle(m)} className={`px-2.5 py-1 rounded-full text-xs ${picked.includes(m) ? 'bg-green-700 text-white' : 'bg-gray-100 text-gray-700'}`}>{m}</button>)}
        </div>
        {msg && <p className={`text-sm ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.t}</p>}
        <button type="submit" disabled={busy} className="btn-primary w-full justify-center">{busy ? 'Submitting...' : 'Submit suggestion'}</button>
      </form>
      {mine.length > 0 && (
        <div className="mt-4 border-t pt-3">
          <p className="text-xs font-semibold text-gray-600 mb-1">Your suggestions</p>
          <ul className="text-sm space-y-1">{mine.map(m => <li key={m.id} className="flex justify-between"><span>{m.name}</span><span className={`badge ${m.status === 'verified' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-800'}`}>{m.status}</span></li>)}</ul>
        </div>
      )}
    </div>
  )
}

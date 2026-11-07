import { useState } from 'react'
import { CheckCircle2 } from 'lucide-react'
import api from '../../services/api'
import { MATERIALS, METHODS, errText } from './options'

/** "I Recycled This": logs a disposal (date, material, quantity, weight, method). Separate from AI results. */
export default function RecycledThisForm({ material = 'plastic', predictionId, onSaved }: { material?: string; predictionId?: number; onSaved?: () => void }) {
  const today = new Date().toISOString().slice(0, 10)
  const [f, setF] = useState({ category: MATERIALS.includes(material) ? material : 'plastic', disposed_on: today, quantity: '', weight_kg: '', method: 'recycling_centre', notes: '' })
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)
  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setF({ ...f, [k]: e.target.value })

  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setMsg(null)
    try {
      await api.post('/environmental/records', { ...f, weight_kg: Number(f.weight_kg), quantity: f.quantity || null, prediction_id: predictionId })
      setMsg({ ok: true, t: `Logged ${f.weight_kg} kg of ${f.category} as recycled.` }); setF({ ...f, quantity: '', weight_kg: '', notes: '' }); onSaved?.()
    } catch (x) { setMsg({ ok: false, t: errText(x, 'Could not save.') }) } finally { setBusy(false) }
  }

  return (
    <form onSubmit={submit} className="grid sm:grid-cols-2 gap-3" aria-label="I recycled this">
      <label className="block"><span className="label">Material</span>
        <select value={f.category} onChange={set('category')} className="input-field capitalize">{MATERIALS.map(m => <option key={m} value={m}>{m}</option>)}</select></label>
      <label className="block"><span className="label">Disposal date</span>
        <input type="date" value={f.disposed_on} max={today} onChange={set('disposed_on')} className="input-field" required /></label>
      <label className="block"><span className="label">Weight (kg)</span>
        <input type="number" step="0.01" min="0.01" max="1000" value={f.weight_kg} onChange={set('weight_kg')} className="input-field" placeholder="e.g. 0.5" required /></label>
      <label className="block"><span className="label">Quantity (items, optional)</span>
        <input type="number" min="1" max="10000" value={f.quantity} onChange={set('quantity')} className="input-field" placeholder="e.g. 4" /></label>
      <label className="block"><span className="label">Recycling method</span>
        <select value={f.method} onChange={set('method')} className="input-field">{Object.entries(METHODS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
      <label className="block"><span className="label">Note (optional)</span>
        <input value={f.notes} onChange={set('notes')} maxLength={500} className="input-field" placeholder="e.g. sold to local kabadiwala" /></label>
      <div className="sm:col-span-2 flex flex-wrap items-center gap-3">
        <button type="submit" disabled={busy} className="btn-primary"><CheckCircle2 size={18} />{busy ? 'Saving…' : 'Save recycling log'}</button>
        {msg && <p role="status" className={`text-sm ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.t}</p>}
      </div>
      <p className="sm:col-span-2 text-xs text-gray-400">Self-reported; used for your goals, report and impact estimate. It does not change the AI result.</p>
    </form>
  )
}

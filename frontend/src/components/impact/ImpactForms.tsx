import { useEffect, useState } from 'react'
import { Plus, Target, Trash2 } from 'lucide-react'
import api from '../../services/api'

const MATERIALS = ['plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'trash']
const err = (e: unknown, f: string) => (e as { response?: { data?: { message?: string } } })?.response?.data?.message || f
interface Rec { id: number; category: string; weight_kg: number; recorded_at: string }

export function LogWeight({ onChange }: { onChange: () => void }) {
  const [f, setF] = useState({ category: 'plastic', weight_kg: '' })
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)
  const [recs, setRecs] = useState<Rec[]>([])
  const loadRecs = () => api.get('/environmental/history').then(r => setRecs(r.data.data)).catch(() => {})
  useEffect(() => { loadRecs() }, [])

  const add = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setMsg(null)
    try { await api.post('/environmental/records', { ...f, weight_kg: Number(f.weight_kg) }); setF({ ...f, weight_kg: '' }); setMsg({ ok: true, t: 'Weight logged.' }); loadRecs(); onChange() }
    catch (x) { setMsg({ ok: false, t: err(x, 'Could not log weight.') }) } finally { setBusy(false) }
  }
  const del = async (id: number) => {
    if (!confirm('Delete this record?')) return
    try { await api.delete(`/environmental/records/${id}`); setRecs(rs => rs.filter(r => r.id !== id)); onChange() } catch { setMsg({ ok: false, t: 'Delete failed.' }) }
  }

  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900 mb-3">Log recycled weight</h3>
      <form onSubmit={add} className="flex flex-wrap gap-2 items-end">
        <select value={f.category} onChange={e => setF({ ...f, category: e.target.value })} className="input-field w-36">{MATERIALS.map(m => <option key={m} value={m}>{m}</option>)}</select>
        <input type="number" step="0.01" min="0.01" max="1000" value={f.weight_kg} onChange={e => setF({ ...f, weight_kg: e.target.value })} placeholder="kg" className="input-field w-28" required />
        <button type="submit" disabled={busy} className="btn-primary"><Plus size={16} />{busy ? 'Saving...' : 'Add'}</button>
      </form>
      {msg && <p className={`text-xs mt-2 ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.t}</p>}
      <p className="text-xs text-gray-400 mt-2">Self-reported weights are used for estimates only and do not earn reward points.</p>
      {recs.length > 0 && (
        <ul className="mt-3 divide-y divide-gray-100 max-h-56 overflow-y-auto">
          {recs.map(r => <li key={r.id} className="flex items-center justify-between py-1.5 text-sm"><span className="capitalize">{r.category} — {r.weight_kg} kg <span className="text-xs text-gray-400">{new Date(r.recorded_at).toLocaleDateString()}</span></span>
            <button onClick={() => del(r.id)} className="text-red-400 hover:text-red-600" aria-label="Delete record"><Trash2 size={14} /></button></li>)}
        </ul>
      )}
    </div>
  )
}

export function GoalCard({ goal, current, onChange }: { goal: number | null; current: number; onChange: () => void }) {
  const [v, setV] = useState(goal ? String(goal) : '')
  const [msg, setMsg] = useState('')
  const pct = goal ? Math.min(100, Math.round((current / goal) * 100)) : 0
  const save = async () => {
    try { await api.put('/environmental/goal', { monthly_kg_goal: Number(v) }); setMsg('Goal saved.'); onChange() } catch (x) { setMsg(err(x, 'Could not save goal.')) }
  }
  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2"><Target size={18} />Monthly waste-reduction goal</h3>
      {goal ? <>
        <div className="h-3 bg-gray-100 rounded-full"><div className="h-3 rounded-full bg-green-500" style={{ width: `${pct}%` }} /></div>
        <p className="text-sm text-gray-600 mt-1">{current} kg of {goal} kg this month ({pct}%)</p>
      </> : <p className="text-sm text-gray-500">Set a monthly recycling goal to track progress.</p>}
      <div className="flex gap-2 mt-3">
        <input type="number" min="0.1" step="0.1" value={v} onChange={e => setV(e.target.value)} placeholder="Goal (kg / month)" className="input-field" />
        <button onClick={save} disabled={!v} className="btn-secondary">Save</button>
      </div>
      {msg && <p className="text-xs mt-1 text-gray-600">{msg}</p>}
    </div>
  )
}

import { useEffect, useState } from 'react'
import { Target, Trash2, Trophy } from 'lucide-react'
import api from '../../services/api'
import { MATERIALS, errText, thisMonth } from './options'

interface Goal { id: number; material: string | null; target_kg: number; done_kg: number; percent: number; achieved: boolean }

export default function GoalsPanel() {
  const [month, setMonth] = useState(thisMonth())
  const [goals, setGoals] = useState<Goal[] | null>(null)
  const [f, setF] = useState({ material: 'plastic', target_kg: '' })
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)
  const load = () => api.get('/goals', { params: { month } }).then(r => setGoals(r.data.data.goals)).catch(() => setMsg({ ok: false, t: 'Could not load goals.' }))
  useEffect(() => { load() }, [month])

  const add = async (e: React.FormEvent) => {
    e.preventDefault(); setMsg(null)
    try { await api.post('/goals', { month, material: f.material || null, target_kg: Number(f.target_kg) }); setF({ ...f, target_kg: '' }); setMsg({ ok: true, t: 'Goal saved.' }); load() }
    catch (x) { setMsg({ ok: false, t: errText(x, 'Could not save goal.') }) }
  }
  const del = async (id: number) => {
    try { await api.delete(`/goals/${id}`); setGoals(g => (g || []).filter(x => x.id !== id)) } catch { setMsg({ ok: false, t: 'Delete failed.' }) }
  }
  return (
    <div className="card space-y-4">
      <div className="flex flex-wrap items-end gap-3">
        <label className="block"><span className="label">Month</span><input type="month" value={month} onChange={e => e.target.value && setMonth(e.target.value)} className="input-field" /></label>
        <form onSubmit={add} className="flex flex-wrap items-end gap-2" aria-label="Add goal">
          <label className="block"><span className="label">Material</span>
            <select value={f.material} onChange={e => setF({ ...f, material: e.target.value })} className="input-field capitalize">
              <option value="">All materials</option>{MATERIALS.map(m => <option key={m} value={m}>{m}</option>)}</select></label>
          <label className="block"><span className="label">Target (kg)</span>
            <input type="number" step="0.1" min="0.1" max="10000" value={f.target_kg} onChange={e => setF({ ...f, target_kg: e.target.value })} className="input-field w-28" required /></label>
          <button type="submit" className="btn-primary"><Target size={16} />Set goal</button>
        </form>
      </div>
      {msg && <p role="status" className={`text-sm ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.t}</p>}
      {goals === null ? <p className="text-sm text-gray-500">Loading…</p> : goals.length === 0 ? <p className="text-sm text-gray-500">No goals for {month}. Example: recycle 2 kg of plastic this month.</p> : (
        <ul className="space-y-3">{goals.map(g => (
          <li key={g.id} className="rounded-xl border border-gray-100 p-3">
            <div className="flex items-center gap-2 text-sm">
              <span className="font-semibold capitalize flex-1">{g.material || 'All materials'}: {g.done_kg} / {g.target_kg} kg</span>
              {g.achieved && <span className="inline-flex items-center gap-1 text-green-700 font-semibold"><Trophy size={14} />Achieved</span>}
              <span className="text-gray-500">{g.percent}%</span>
              <button onClick={() => del(g.id)} aria-label={`Delete ${g.material || 'all materials'} goal`} className="text-red-400 hover:text-red-600 p-1"><Trash2 size={15} /></button>
            </div>
            <div className="h-2.5 bg-gray-100 rounded-full mt-2" role="progressbar" aria-valuenow={g.percent} aria-valuemin={0} aria-valuemax={100}>
              <div className={`h-2.5 rounded-full ${g.achieved ? 'bg-green-600' : 'bg-green-400'}`} style={{ width: `${g.percent}%` }} /></div>
          </li>))}</ul>)}
      <p className="text-xs text-gray-400">Progress counts the weights you log with "I Recycled This" in that month.</p>
    </div>
  )
}

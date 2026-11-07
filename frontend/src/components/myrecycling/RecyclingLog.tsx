import { useEffect, useState } from 'react'
import { Trash2 } from 'lucide-react'
import api from '../../services/api'
import RecycledThisForm from './RecycledThisForm'
import { METHODS } from './options'

interface Rec { id: number; category: string; weight_kg: number; quantity: number | null; method: string | null; recorded_at: string; notes: string | null }

export default function RecyclingLog() {
  const [recs, setRecs] = useState<Rec[] | null>(null)
  const [err, setErr] = useState('')
  const load = () => api.get('/environmental/history').then(r => setRecs(r.data.data)).catch(() => setErr('Could not load your log.'))
  useEffect(() => { load() }, [])
  const del = async (id: number) => {
    if (!confirm('Delete this recycling entry?')) return
    try { await api.delete(`/environmental/records/${id}`); setRecs(rs => (rs || []).filter(r => r.id !== id)) } catch { setErr('Delete failed.') }
  }
  return (
    <div className="space-y-4">
      <div className="card"><h3 className="font-semibold text-gray-900 mb-3">I recycled something</h3><RecycledThisForm onSaved={load} /></div>
      <div className="card">
        <h3 className="font-semibold text-gray-900 mb-3">My recycling log</h3>
        {err && <p className="text-sm text-red-600 mb-2">{err}</p>}
        {recs === null ? <p className="text-sm text-gray-500">Loading…</p> : recs.length === 0 ? <p className="text-sm text-gray-500">Nothing logged yet. Use the form above after you recycle something.</p> : (
          <div className="overflow-x-auto"><table className="w-full text-sm">
            <thead><tr className="text-left text-gray-500 border-b"><th className="py-2">Date</th><th>Material</th><th>Weight</th><th>Items</th><th>Method</th><th></th></tr></thead>
            <tbody>{recs.map(r => (
              <tr key={r.id} className="border-b border-gray-50">
                <td className="py-2">{new Date(r.recorded_at).toLocaleDateString()}</td><td className="capitalize">{r.category}</td><td>{r.weight_kg} kg</td>
                <td>{r.quantity ?? '—'}</td><td>{r.method ? METHODS[r.method] : '—'}</td>
                <td className="text-right"><button onClick={() => del(r.id)} aria-label="Delete entry" className="text-red-400 hover:text-red-600 p-1"><Trash2 size={15} /></button></td>
              </tr>))}</tbody>
          </table></div>)}
      </div>
    </div>
  )
}

import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Plus, Edit, Trash2, CheckCircle, XCircle, MapPin, Users } from 'lucide-react'
import api from '../../services/api'
import PageHeader from '../../components/shared/PageHeader'
import LoadingSpinner from '../../components/shared/LoadingSpinner'
import { RecyclingCentre } from '../../types'
import CentreFormModal from '../../components/admin/CentreFormModal'

type Row = RecyclingCentre & { suggested_by: number | null }
const err = (e: unknown, f: string) => (e as { response?: { data?: { message?: string } } })?.response?.data?.message || f

export default function AdminCentres() {
  const [status, setStatus] = useState<'pending' | 'verified' | 'all'>('pending')
  const [rows, setRows] = useState<Row[]>([])
  const [pending, setPending] = useState(0)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<number | null>(null)
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)
  const [params, setParams] = useSearchParams()
  const [modalOpen, setModalOpen] = useState(params.get('add') === '1')  // dashboard "Add Recycling Centre" deep link
  useEffect(() => { if (params.get('add')) setParams({}, { replace: true }) }, [])
  const [editing, setEditing] = useState<RecyclingCentre | null>(null)

  const load = () => {
    setLoading(true)
    api.get(`/admin/centres-review?status=${status}`).then(r => { setRows(r.data.data.items); setPending(r.data.data.pending_count) })
      .catch(() => setMsg({ ok: false, t: 'Could not load centres.' })).finally(() => setLoading(false))
  }
  useEffect(load, [status])

  const act = async (c: Row, kind: 'verify' | 'reject' | 'delete') => {
    if (kind === 'delete' && !confirm(`Delete "${c.name}" permanently?`)) return
    let reason = ''
    if (kind === 'reject') { const r = prompt('Reason for rejecting (shown to the person who suggested it):', 'Could not be verified'); if (r === null) return; reason = r }
    setBusy(c.id); setMsg(null)
    try {
      if (kind === 'verify') await api.post(`/admin/centres-review/${c.id}/verify`)
      else if (kind === 'reject') await api.post(`/admin/centres-review/${c.id}/reject`, { reason })
      else await api.delete(`/admin/centres/${c.id}`)
      setMsg({ ok: true, t: kind === 'verify' ? `"${c.name}" is now public.` : kind === 'reject' ? 'Suggestion rejected.' : 'Centre deleted.' }); load()
    } catch (e) { setMsg({ ok: false, t: err(e, 'Action failed.') }) } finally { setBusy(null) }
  }

  return (
    <div>
      <PageHeader title="Recycling Centres" subtitle={`${pending} suggestion${pending === 1 ? '' : 's'} awaiting review`}
        action={<button onClick={() => { setEditing(null); setModalOpen(true) }} className="btn-primary"><Plus size={16} />Add Centre</button>} />
      <div className="flex gap-2 mb-4">
        {(['pending', 'verified', 'all'] as const).map(s => <button key={s} onClick={() => setStatus(s)} className={`px-3 py-1.5 rounded-full text-xs font-medium capitalize ${status === s ? 'bg-green-700 text-white' : 'bg-gray-100 text-gray-700'}`}>{s}{s === 'pending' && pending ? ` (${pending})` : ''}</button>)}
      </div>
      {msg && <div className={`rounded-lg p-3 text-sm mb-4 ${msg.ok ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>{msg.t}</div>}
      {loading ? <LoadingSpinner /> : rows.length === 0 ? <div className="card text-center text-gray-500 py-10">No {status === 'all' ? '' : status} centres.</div> : (
        <div className="space-y-3">
          {rows.map(c => (
            <div key={c.id} className="card flex flex-wrap items-center gap-4">
              <div className="flex-1 min-w-60">
                <div className="flex items-center gap-2 mb-0.5">
                  <span className="font-medium text-gray-900">{c.name}</span>
                  {c.is_verified ? <span className="badge bg-green-100 text-green-700">Verified</span> : <span className="badge bg-yellow-100 text-yellow-800">Pending</span>}
                  {c.suggested_by && <span className="badge bg-blue-50 text-blue-700 gap-1"><Users size={11} />Suggested by user #{c.suggested_by}</span>}
                </div>
                <p className="text-xs text-gray-500">{[c.address, c.city].filter(Boolean).join(', ') || 'No address'} · {c.materials.map(m => m.material_name).join(', ') || 'no materials'}</p>
                <a href={`https://www.openstreetmap.org/?mlat=${c.latitude}&mlon=${c.longitude}#map=18/${c.latitude}/${c.longitude}`} target="_blank" rel="noopener noreferrer" className="text-xs text-green-700 hover:underline flex items-center gap-1 mt-1"><MapPin size={11} />Check location ({c.latitude?.toFixed(4)}, {c.longitude?.toFixed(4)})</a>
              </div>
              <div className="flex gap-2">
                {!c.is_verified && <button disabled={busy === c.id} onClick={() => act(c, 'verify')} className="btn-primary text-xs py-1.5 px-3"><CheckCircle size={14} />Verify</button>}
                {!c.is_verified && <button disabled={busy === c.id} onClick={() => act(c, 'reject')} className="btn-secondary text-xs py-1.5 px-3"><XCircle size={14} />Reject</button>}
                <button onClick={() => { setEditing(c); setModalOpen(true) }} className="p-1.5 rounded hover:bg-gray-100" aria-label="Edit"><Edit size={15} className="text-blue-600" /></button>
                <button disabled={busy === c.id} onClick={() => act(c, 'delete')} className="p-1.5 rounded hover:bg-red-50" aria-label="Delete"><Trash2 size={15} className="text-red-500" /></button>
              </div>
            </div>
          ))}
        </div>
      )}
      {modalOpen && <CentreFormModal centre={editing} onClose={() => setModalOpen(false)} onSaved={() => { setModalOpen(false); load() }} />}
    </div>
  )
}

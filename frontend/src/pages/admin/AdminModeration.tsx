import { useEffect, useState } from 'react'
import { EyeOff, Eye, Trash2, CheckCircle, UserX } from 'lucide-react'
import api from '../../services/api'
import PageHeader from '../../components/shared/PageHeader'
import LoadingSpinner from '../../components/shared/LoadingSpinner'
import ChallengeCreateForm from '../../components/community/ChallengeCreateForm'
import ChallengeAdminList from '../../components/community/ChallengeAdminList'
import { errMsg } from '../../components/community/types'

interface ReportRow {
  id: number; item_type: 'post' | 'comment' | 'event'; item_id: number; reason: string; details: string | null
  status: string; created_at: string; report_count: number
  item: { id: number; title: string | null; text: string; status: string; author_id: number | null } | null
}

export default function AdminModeration() {
  const [status, setStatus] = useState<'open' | 'resolved' | 'all'>('open')
  const [rows, setRows] = useState<ReportRow[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<string | null>(null)
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null)
  const [chKey, setChKey] = useState(0)

  const load = () => {
    setLoading(true)
    api.get(`/admin/community/reports?status=${status}`).then(r => setRows(r.data.data)).catch(() => setMsg({ ok: false, text: 'Could not load reports.' })).finally(() => setLoading(false))
  }
  useEffect(load, [status])

  const run = async (key: string, fn: () => Promise<unknown>, okText: string, confirmText?: string) => {
    if (confirmText && !confirm(confirmText)) return
    setBusy(key); setMsg(null)
    try { await fn(); setMsg({ ok: true, text: okText }); load() } catch (e) { setMsg({ ok: false, text: errMsg(e, 'Action failed.') }) } finally { setBusy(null) }
  }

  return (
    <div>
      <PageHeader title="Community Moderation" subtitle="Review reported content, moderate items and create challenges" />
      {msg && <div className={`rounded-lg p-3 text-sm mb-4 ${msg.ok ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>{msg.text}</div>}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-3">
          <div className="flex gap-2">
            {(['open', 'resolved', 'all'] as const).map(s => <button key={s} onClick={() => setStatus(s)} className={`px-3 py-1 rounded-full text-xs font-medium capitalize ${status === s ? 'bg-green-700 text-white' : 'bg-gray-100 text-gray-600'}`}>{s}</button>)}
          </div>
          {loading ? <div className="flex justify-center py-10"><LoadingSpinner /></div>
            : rows.length === 0 ? <div className="card text-center text-gray-500 py-10">No {status === 'all' ? '' : status} reports.</div>
            : rows.map(r => {
              const k = `${r.item_type}-${r.item_id}`
              return (
                <div key={r.id} className="card">
                  <div className="flex flex-wrap items-center gap-2 mb-2">
                    <span className="badge bg-gray-100 text-gray-700 capitalize">{r.item_type} #{r.item_id}</span>
                    <span className="badge bg-red-100 text-red-700">{r.reason}</span>
                    <span className="text-xs text-gray-500">{r.report_count} report{r.report_count === 1 ? '' : 's'}</span>
                    {r.item && <span className="badge bg-yellow-100 text-yellow-800">item: {r.item.status}</span>}
                    <span className="text-xs text-gray-400 ml-auto">{new Date(r.created_at).toLocaleString()}</span>
                  </div>
                  {r.item ? <div className="bg-gray-50 rounded-lg p-3 text-sm">{r.item.title && <p className="font-semibold">{r.item.title}</p>}<p className="text-gray-700">{r.item.text || '(no text)'}</p></div> : <p className="text-sm text-gray-400">Item no longer exists.</p>}
                  {r.details && <p className="text-xs text-gray-500 mt-2">Reporter note: {r.details}</p>}
                  {r.item && (
                    <div className="flex flex-wrap gap-2 mt-3 text-sm">
                      <button disabled={busy === k} onClick={() => run(k, () => api.post(`/admin/community/items/${r.item_type}/${r.item_id}/hide`), 'Item hidden.')} className="btn-secondary py-1 px-3"><EyeOff size={14} />Hide</button>
                      <button disabled={busy === k} onClick={() => run(k, () => api.post(`/admin/community/items/${r.item_type}/${r.item_id}/restore`), 'Item restored.')} className="btn-secondary py-1 px-3"><Eye size={14} />Restore</button>
                      <button disabled={busy === k} onClick={() => run(k, () => api.post(`/admin/community/items/${r.item_type}/${r.item_id}/remove`), 'Item removed.', 'Remove this item permanently from public view?')} className="btn-danger py-1 px-3 flex items-center gap-1"><Trash2 size={14} />Remove</button>
                      {r.status === 'open' && <button disabled={busy === k} onClick={() => run(k, () => api.post(`/admin/community/reports/${r.id}/resolve`), 'Reports resolved.')} className="btn-primary py-1 px-3"><CheckCircle size={14} />Resolve</button>}
                      {r.item.author_id && <button disabled={busy === k} onClick={() => run(k, () => api.post(`/admin/community/users/${r.item!.author_id}/deactivate`), 'Author deactivated.', 'Deactivate the author of this content? They will not be able to log in.')} className="text-red-600 hover:underline flex items-center gap-1 ml-auto"><UserX size={14} />Deactivate author</button>}
                    </div>
                  )}
                </div>
              )
            })}
        </div>
        <div className="space-y-6"><ChallengeCreateForm onCreated={() => setChKey(k => k + 1)} /><ChallengeAdminList refreshKey={chKey} /></div>
      </div>
    </div>
  )
}

import { useEffect, useState } from 'react'
import { Download, Search, Trash2 } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import HistoryRow, { HistoryItem } from '../components/history/HistoryRow'
import { downloadAuthFile } from '../utils/authFiles'

const CATEGORIES = ['plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'trash', 'uncertain']

export default function PredictionHistory() {
  const [items, setItems] = useState<HistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pages, setPages] = useState(1)
  const [total, setTotal] = useState(0)
  const [f, setF] = useState({ search: '', category: '', from: '', to: '', sort: 'newest' })
  const [deleting, setDeleting] = useState<number | null>(null)
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null)

  const query = () => new URLSearchParams(Object.entries({ ...f, page: String(page) }).filter(([, v]) => v)).toString()
  const load = () => {
    setLoading(true)
    api.get(`/history/?${query()}`).then(r => { setItems(r.data.data.items); setTotal(r.data.data.total); setPages(r.data.data.pages || 1) })
      .catch(() => setMsg({ ok: false, text: 'Could not load history.' })).finally(() => setLoading(false))
  }
  useEffect(() => { const t = setTimeout(load, 250); return () => clearTimeout(t) }, [page, f])
  const set = (k: keyof typeof f) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => { setF({ ...f, [k]: e.target.value }); setPage(1) }

  const remove = async (id: number) => {
    if (!confirm('Delete this record and its image?')) return
    setDeleting(id)
    try { await api.delete(`/history/${id}`); setItems(xs => xs.filter(x => x.id !== id)); setTotal(t => t - 1) } catch { setMsg({ ok: false, text: 'Delete failed.' }) } finally { setDeleting(null) }
  }
  const clearAll = async () => {
    if (!confirm(`Permanently delete ALL ${total} records and images? This cannot be undone.`)) return
    try { const r = await api.delete('/history/', { data: { confirm: true } }); setMsg({ ok: true, text: r.data.message }); setPage(1); load() } catch { setMsg({ ok: false, text: 'Could not clear history.' }) }
  }
  const exportFile = async (kind: 'csv' | 'pdf') => {
    const p = new URLSearchParams(Object.entries({ category: f.category, from: f.from, to: f.to }).filter(([, v]) => v))
    try { await downloadAuthFile(`/reports/${kind}?${p}`, `ecovision_history.${kind}`) } catch { setMsg({ ok: false, text: `Could not export ${kind.toUpperCase()}.` }) }
  }

  return (
    <div>
      <PageHeader title="Prediction History" subtitle={`${total} record${total === 1 ? '' : 's'}`}
        action={<div className="flex gap-2">
          <button onClick={() => exportFile('csv')} className="btn-secondary text-sm py-1.5"><Download size={14} />CSV</button>
          <button onClick={() => exportFile('pdf')} className="btn-secondary text-sm py-1.5"><Download size={14} />PDF</button>
          <button onClick={clearAll} disabled={total === 0} className="btn-danger text-sm py-1.5 flex items-center gap-1"><Trash2 size={14} />Clear all</button>
        </div>} />
      <div className="card mb-4 grid grid-cols-2 md:grid-cols-5 gap-2">
        <div className="relative col-span-2 md:col-span-1"><Search size={15} className="absolute left-3 top-3 text-gray-400" /><input value={f.search} onChange={set('search')} placeholder="Search category..." className="input-field pl-9" /></div>
        <select value={f.category} onChange={set('category')} className="input-field"><option value="">All categories</option>{CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}</select>
        <input type="date" value={f.from} onChange={set('from')} className="input-field" aria-label="From date" />
        <input type="date" value={f.to} onChange={set('to')} className="input-field" aria-label="To date" />
        <select value={f.sort} onChange={set('sort')} className="input-field"><option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="confidence">Highest confidence</option></select>
      </div>
      {msg && <div className={`rounded-lg p-3 text-sm mb-4 ${msg.ok ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>{msg.text}</div>}
      {loading ? <div className="flex justify-center py-8"><LoadingSpinner /></div>
        : items.length === 0 ? <div className="card text-center py-10 text-gray-400">No records match these filters.</div>
        : <div className="space-y-2">{items.map(i => <HistoryRow key={i.id} item={i} deleting={deleting === i.id} onDelete={() => remove(i.id)} />)}</div>}
      {pages > 1 && (
        <div className="flex justify-center items-center gap-3 pt-4">
          <button onClick={() => setPage(p => p - 1)} disabled={page === 1} className="btn-secondary text-sm py-1.5">Previous</button>
          <span className="text-sm text-gray-500">Page {page} of {pages}</span>
          <button onClick={() => setPage(p => p + 1)} disabled={page >= pages} className="btn-secondary text-sm py-1.5">Next</button>
        </div>
      )}
    </div>
  )
}

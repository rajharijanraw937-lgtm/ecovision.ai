import { useEffect, useState } from 'react'
import api from '../../services/api'
import { PageTitle, Panel, Tag, Btn, field, Notice, useNotice, errText, Pager, Empty } from '../../components/admin/ui'
import { AdminPrediction, CATEGORIES } from '../../components/admin/people/PredictionTypes'
import { Thumb } from '../../components/admin/people/Thumb'
import { PredictionDetailModal } from '../../components/admin/people/PredictionDetailModal'

const emptyFilters = { category: '', source: '', confident: '', corrected: false, user: '', from: '', to: '' }

export default function AdminPredictions() {
  const [items, setItems] = useState<AdminPrediction[]>([])
  const [total, setTotal] = useState(0)
  const [pages, setPages] = useState(1)
  const [page, setPage] = useState(1)
  const [f, setF] = useState(emptyFilters)
  const [loading, setLoading] = useState(true)
  const [selected, setSelected] = useState<AdminPrediction | null>(null)
  const [deleting, setDeleting] = useState(false)
  const n = useNotice()

  const load = () => {
    setLoading(true)
    const params = new URLSearchParams({ page: String(page) })
    if (f.category) params.set('category', f.category)
    if (f.source) params.set('source', f.source)
    if (f.confident) params.set('confident', f.confident)
    if (f.corrected) params.set('corrected', 'yes')
    if (f.user) params.set('user', f.user)
    if (f.from) params.set('from', f.from)
    if (f.to) params.set('to', f.to)
    api.get(`/admin/predictions-manage?${params}`)
      .then(r => { setItems(r.data.data.items); setTotal(r.data.data.total); setPages(r.data.data.pages) })
      .catch(() => n.fail('Could not load predictions.'))
      .finally(() => setLoading(false))
  }

  useEffect(() => { const t = setTimeout(load, 300); return () => clearTimeout(t) }, [page, f])

  const remove = async (p: AdminPrediction) => {
    if (!confirm(`Delete prediction #${p.id}?`)) return
    setDeleting(true); n.clear()
    try {
      await api.delete(`/admin/predictions-manage/${p.id}`)
      n.ok('Prediction deleted.'); setSelected(null); load()
    } catch (e) { n.fail(errText(e, 'Could not delete prediction.')) } finally { setDeleting(false) }
  }

  const set = (k: keyof typeof f, v: string | boolean) => { setPage(1); setF(prev => ({ ...prev, [k]: v })) }

  return (
    <div>
      <PageTitle title="Predictions" subtitle={`${total} prediction${total === 1 ? '' : 's'}`} />
      <Notice msg={n.msg} />
      <Panel>
        <div className="flex flex-wrap gap-3 mb-4 items-center">
          <select className={`${field} w-36`} value={f.category} onChange={e => set('category', e.target.value)}>
            <option value="">All categories</option>
            {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
          <select className={`${field} w-32`} value={f.source} onChange={e => set('source', e.target.value)}>
            <option value="">All sources</option>
            <option value="upload">Upload</option>
            <option value="camera">Camera</option>
          </select>
          <select className={`${field} w-32`} value={f.confident} onChange={e => set('confident', e.target.value)}>
            <option value="">Any confidence</option>
            <option value="yes">Confident</option>
            <option value="no">Uncertain</option>
          </select>
          <label className="flex items-center gap-1.5 text-sm text-slate-700"><input type="checkbox" checked={f.corrected} onChange={e => set('corrected', e.target.checked)} />Corrected only</label>
          <input className={`${field} w-48`} placeholder="User email" value={f.user} onChange={e => set('user', e.target.value)} />
          <input type="date" className={`${field} w-36`} value={f.from} onChange={e => set('from', e.target.value)} />
          <input type="date" className={`${field} w-36`} value={f.to} onChange={e => set('to', e.target.value)} />
          <Btn tone="ghost" onClick={() => { setPage(1); setF(emptyFilters) }}>Clear filters</Btn>
        </div>
        {loading ? <Empty>Loading…</Empty> : items.length === 0 ? <Empty>No predictions match these filters.</Empty> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead><tr className="text-left text-xs uppercase text-slate-500 border-b border-slate-100">
                <th className="py-2 pr-4"></th><th className="py-2 pr-4">Category</th><th className="py-2 pr-4">Confidence</th>
                <th className="py-2 pr-4">Source</th><th className="py-2 pr-4">User</th><th className="py-2 pr-4">Correction</th><th className="py-2">Date</th>
              </tr></thead>
              <tbody>{items.map(p => (
                <tr key={p.id} className="border-b border-slate-50 hover:bg-slate-50 cursor-pointer" onClick={() => setSelected(p)}>
                  <td className="py-2 pr-4"><Thumb path={p.has_image ? `/admin/predictions-manage/${p.id}/image` : null} /></td>
                  <td className="py-2 pr-4"><Tag tone={p.is_confident ? 'green' : 'amber'}>{p.predicted_category}</Tag></td>
                  <td className="py-2 pr-4 text-slate-600">{p.confidence}%</td>
                  <td className="py-2 pr-4 text-slate-600">{p.source}</td>
                  <td className="py-2 pr-4 text-slate-600">{p.user_email}</td>
                  <td className="py-2 pr-4">{p.correction ? <Tag tone="rose">→ {p.correction}</Tag> : '–'}</td>
                  <td className="py-2 text-slate-500 text-xs">{new Date(p.created_at).toLocaleDateString()}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
        <Pager page={page} pages={pages} onPage={setPage} />
      </Panel>
      {selected && <PredictionDetailModal p={selected} onClose={() => setSelected(null)} onDelete={() => remove(selected)} deleting={deleting} />}
    </div>
  )
}

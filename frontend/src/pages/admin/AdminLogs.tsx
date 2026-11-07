import { useCallback, useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Search } from 'lucide-react'
import api from '../../services/api'
import { Panel, field, Pager, Empty, PageTitle, errText, Notice, useNotice } from '../../components/admin/ui'
import { LogRow, LogItem } from '../../components/admin/dashboard/LogRow'

type Kind = 'all' | 'user' | 'admin' | 'error'

const TABS: { key: Kind; label: string }[] = [
  { key: 'all', label: 'All' },
  { key: 'user', label: 'User activity' },
  { key: 'admin', label: 'Admin actions' },
  { key: 'error', label: 'System errors' },
]

export default function AdminLogs() {
  const [params, setParams] = useSearchParams()
  const kind = (params.get('kind') as Kind) || 'all'
  const [search, setSearch] = useState(params.get('q') || '')
  const [q, setQ] = useState(params.get('q') || '')
  const [page, setPage] = useState(1)
  const [items, setItems] = useState<LogItem[]>([])
  const [pages, setPages] = useState(1)
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [expanded, setExpanded] = useState<number | null>(null)
  const notice = useNotice()

  useEffect(() => {
    const t = setTimeout(() => setQ(search), 350)
    return () => clearTimeout(t)
  }, [search])

  useEffect(() => { setPage(1) }, [kind, q])

  const load = useCallback(async () => {
    setLoading(true)
    notice.clear()
    try {
      const res = await api.get('/admin/logs-manage', { params: { kind, q: q || undefined, page } })
      setItems(res.data.data.items)
      setPages(res.data.data.pages)
      setTotal(res.data.data.total)
    } catch (e) {
      notice.fail(errText(e, 'Failed to load logs.'))
    } finally {
      setLoading(false)
    }
  }, [kind, q, page])

  useEffect(() => { load() }, [load])

  const setKind = (k: Kind) => {
    const next = new URLSearchParams(params)
    if (k === 'all') next.delete('kind')
    else next.set('kind', k)
    setParams(next, { replace: true })
  }

  return (
    <div>
      <PageTitle title="Logs" subtitle={`${total} entries`} />
      <Notice msg={notice.msg} />

      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex gap-1.5 bg-slate-100 rounded-lg p-1">
          {TABS.map(t => (
            <button
              key={t.key}
              onClick={() => setKind(t.key)}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition ${kind === t.key ? 'bg-white text-green-700 shadow-sm' : 'text-slate-600 hover:text-slate-900'}`}
            >
              {t.label}
            </button>
          ))}
        </div>
        <div className="relative w-full sm:w-72">
          <Search size={16} className="absolute left-2.5 top-2.5 text-slate-400" />
          <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search action, resource, email…" className={`${field} pl-8`} />
        </div>
      </div>

      <Panel>
        {loading && items.length === 0 && <p className="text-slate-500 py-6 text-center">Loading…</p>}
        {!loading && items.length === 0 && <Empty>No log entries match this view.</Empty>}

        {items.length > 0 && (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs uppercase tracking-wide text-slate-500 border-b border-slate-100">
                <th className="py-2 pr-3 w-8"></th>
                <th className="py-2 pr-3">Time</th>
                <th className="py-2 pr-3">User</th>
                <th className="py-2 pr-3">Action</th>
                <th className="py-2 pr-3">Resource</th>
                <th className="py-2 pr-3">IP</th>
              </tr>
            </thead>
            <tbody>
              {items.map(it => (
                <LogRow key={it.id} item={it} expanded={expanded === it.id} onToggle={() => setExpanded(expanded === it.id ? null : it.id)} />
              ))}
            </tbody>
          </table>
        )}

        <Pager page={page} pages={pages} onPage={setPage} />
      </Panel>
    </div>
  )
}

import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Trash2 } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Panel, Btn, Notice, useNotice, Pager, Empty } from '../../components/admin/ui'

interface Note { id: number; title: string; body: string | null; link: string | null; is_read: boolean; created_at: string }

/** Admin alerts (new signups, place suggestions, reports, AI corrections) land here instead of email/SMS. */
export default function AdminInbox() {
  const [items, setItems] = useState<Note[]>([])
  const [unread, setUnread] = useState(0)
  const [page, setPage] = useState(1)
  const [pages, setPages] = useState(1)
  const [loading, setLoading] = useState(true)
  const n = useNotice()
  const navigate = useNavigate()

  const load = () => {
    setLoading(true)
    api.get('/notifications/', { params: { type: 'admin', page } })
      .then(r => { setItems(r.data.data.items); setUnread(r.data.data.unread_count); setPages(r.data.data.pages) })
      .catch(() => n.fail('Could not load notifications.'))
      .finally(() => setLoading(false))
  }
  useEffect(load, [page])

  const open = async (x: Note) => {
    if (!x.is_read) await api.post(`/notifications/${x.id}/read`).catch(() => {})
    if (x.link) navigate(x.link); else load()
  }
  const markAll = () => api.post('/notifications/read-all', null, { params: { type: 'admin' } })
    .then(() => { n.ok('All notifications marked read.'); load() }).catch(() => n.fail('Failed to mark all read.'))
  const remove = (id: number) => api.delete(`/notifications/${id}`)
    .then(() => { n.ok('Notification deleted.'); load() }).catch(() => n.fail('Failed to delete.'))

  return (
    <div>
      <PageTitle title="Notifications" subtitle={`${unread} unread — new users, place suggestions, reports and AI corrections`}
        action={<Btn onClick={markAll} disabled={unread === 0}>Mark all read</Btn>} />
      <Notice msg={n.msg} />
      <Panel>
        {loading ? <p className="text-sm text-slate-500 py-6 text-center">Loading...</p>
          : items.length === 0 ? <Empty>No admin notifications yet.</Empty>
          : <ul className="divide-y divide-slate-100">{items.map(x => (
            <li key={x.id} className={`flex items-start gap-3 py-3 ${x.is_read ? '' : 'bg-green-50/60 -mx-3 px-3 rounded'}`}>
              <button onClick={() => open(x)} className="flex-1 text-left">
                <p className={`text-sm ${x.is_read ? 'text-slate-700' : 'font-semibold text-slate-900'}`}>{x.title}</p>
                {x.body && <p className="text-sm text-slate-500">{x.body}</p>}
                <p className="text-xs text-slate-400 mt-0.5">{new Date(x.created_at).toLocaleString()}</p>
              </button>
              <button onClick={() => remove(x.id)} aria-label="Delete" className="p-1.5 rounded text-rose-500 hover:bg-rose-50"><Trash2 size={16} /></button>
            </li>))}</ul>}
        <Pager page={page} pages={pages} onPage={setPage} />
      </Panel>
    </div>
  )
}

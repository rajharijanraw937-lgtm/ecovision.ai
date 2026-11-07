import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Eye, Pencil, Power, Trash2 } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Panel, Tag, Btn, field, Notice, useNotice, errText, Pager, Empty } from '../../components/admin/ui'
import { AdminUser, AdminUserDetail } from '../../components/admin/people/types'
import { Avatar } from '../../components/admin/people/Avatar'
import { UserViewModal } from '../../components/admin/people/UserViewModal'
import { UserEditModal } from '../../components/admin/people/UserEditModal'

export default function AdminUsers() {
  const [items, setItems] = useState<AdminUser[]>([])
  const [total, setTotal] = useState(0)
  const [pages, setPages] = useState(1)
  const [page, setPage] = useState(1)
  const [params] = useSearchParams()
  const [q, setQ] = useState(params.get('q') || '')
  useEffect(() => { const v = params.get('q'); if (v !== null) { setPage(1); setQ(v) } }, [params])  // header search lands here
  const [role, setRole] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<number | null>(null)
  const [viewing, setViewing] = useState<AdminUserDetail | null>(null)
  const [editing, setEditing] = useState<AdminUser | null>(null)
  const n = useNotice()

  const load = () => {
    setLoading(true)
    const params = new URLSearchParams({ page: String(page) })
    if (q) params.set('q', q)
    if (role) params.set('role', role)
    if (status) params.set('status', status)
    api.get(`/admin/users-manage?${params}`)
      .then(r => { setItems(r.data.data.items); setTotal(r.data.data.total); setPages(r.data.data.pages) })
      .catch(() => n.fail('Could not load users.'))
      .finally(() => setLoading(false))
  }

  useEffect(() => { const t = setTimeout(load, q ? 350 : 0); return () => clearTimeout(t) }, [page, role, status, q])

  const view = async (u: AdminUser) => {
    try {
      const r = await api.get(`/admin/users-manage/${u.id}`)
      setViewing(r.data.data)
    } catch (e) { n.fail(errText(e, 'Could not load user.')) }
  }

  const toggleActive = async (u: AdminUser) => {
    setBusy(u.id); n.clear()
    try {
      await api.put(`/admin/users-manage/${u.id}`, { is_active: !u.is_active })
      n.ok(`${u.email} is now ${u.is_active ? 'inactive' : 'active'}.`); load()
    } catch (e) { n.fail(errText(e, 'Action failed.')) } finally { setBusy(null) }
  }

  const remove = async (u: AdminUser) => {
    if (!confirm(`Delete ${u.email} and all their data? This cannot be undone.`)) return
    setBusy(u.id); n.clear()
    try {
      await api.delete(`/admin/users/${u.id}`)
      n.ok('User deleted.'); load()
    } catch (e) { n.fail(errText(e, 'Could not delete user.')) } finally { setBusy(null) }
  }

  return (
    <div>
      <PageTitle title="User Management" subtitle={`${total} registered user${total === 1 ? '' : 's'}`}
        action={<div className="flex gap-2"><Link to="/admin/broadcast" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium border border-slate-300 bg-white hover:bg-green-50 text-slate-700">Broadcast message</Link><Link to="/admin/moderation" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium border border-slate-300 bg-white hover:bg-green-50 text-slate-700">Community moderation</Link></div>} />
      <Notice msg={n.msg} />
      <Panel>
        <div className="flex flex-wrap gap-3 mb-4">
          <input className={`${field} max-w-xs`} placeholder="Search name, email, city or phone" value={q} onChange={e => { setPage(1); setQ(e.target.value) }} />
          <select className={`${field} w-36`} value={role} onChange={e => { setPage(1); setRole(e.target.value) }}>
            <option value="">All roles</option>
            <option value="user">User</option>
            <option value="admin">Admin</option>
          </select>
          <select className={`${field} w-36`} value={status} onChange={e => { setPage(1); setStatus(e.target.value) }}>
            <option value="">All statuses</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
          </select>
        </div>
        {loading ? <Empty>Loading…</Empty> : items.length === 0 ? <Empty>No users match these filters.</Empty> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead><tr className="text-left text-xs uppercase text-slate-500 border-b border-slate-100">
                <th className="py-2 pr-4">User</th><th className="py-2 pr-4">City</th><th className="py-2 pr-4">Phone</th>
                <th className="py-2 pr-4">Role</th><th className="py-2 pr-4">Status</th><th className="py-2 pr-4">Predictions</th>
                <th className="py-2 pr-4">Points</th><th className="py-2 pr-4">Joined</th><th className="py-2"></th>
              </tr></thead>
              <tbody>{items.map(u => (
                <tr key={u.id} className="border-b border-slate-50 hover:bg-slate-50">
                  <td className="py-2 pr-4"><div className="flex items-center gap-2"><Avatar name={u.profile?.full_name || null} email={u.email} /><div><p className="font-medium text-slate-800">{u.profile?.full_name || '(no name)'}</p><p className="text-xs text-slate-500">{u.email}</p></div></div></td>
                  <td className="py-2 pr-4 text-slate-600">{u.profile?.city || '–'}</td>
                  <td className="py-2 pr-4 text-slate-600">{u.profile?.phone || '–'}</td>
                  <td className="py-2 pr-4"><Tag tone="green">{u.role}</Tag></td>
                  <td className="py-2 pr-4"><Tag tone={u.is_active ? 'emerald' : 'rose'}>{u.is_active ? 'active' : 'inactive'}</Tag></td>
                  <td className="py-2 pr-4 text-slate-600">{u.stats.predictions}</td>
                  <td className="py-2 pr-4 text-slate-600">{u.stats.points}</td>
                  <td className="py-2 pr-4 text-slate-500 text-xs">{new Date(u.created_at).toLocaleDateString()}</td>
                  <td className="py-2">
                    <div className="flex gap-1 justify-end">
                      <Btn tone="ghost" onClick={() => view(u)} aria-label="View"><Eye size={14} /></Btn>
                      <Btn tone="ghost" onClick={() => setEditing(u)} aria-label="Edit"><Pencil size={14} /></Btn>
                      <Btn tone="ghost" disabled={busy === u.id} onClick={() => toggleActive(u)} aria-label="Toggle active"><Power size={14} /></Btn>
                      <Btn tone="danger" disabled={busy === u.id} onClick={() => remove(u)} aria-label="Delete"><Trash2 size={14} /></Btn>
                    </div>
                  </td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
        <Pager page={page} pages={pages} onPage={setPage} />
      </Panel>
      {viewing && <UserViewModal user={viewing} onClose={() => setViewing(null)} />}
      {editing && <UserEditModal user={editing} onClose={() => setEditing(null)} onSaved={() => { setEditing(null); n.ok('User updated.'); load() }} />}
    </div>
  )
}

import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Bell, Trophy, Target, CalendarDays, Info, Trash2, CheckCheck } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import NotificationPrefs from '../components/rewards/NotificationPrefs'
import DeliveryChannels from '../components/rewards/DeliveryChannels'

interface Note { id: number; type: string; title: string; body: string | null; link: string | null; is_read: boolean; created_at: string }

const ICONS: Record<string, typeof Bell> = { reminder: Bell, achievement: Trophy, challenge: Target, event: CalendarDays, info: Info }

export default function Notifications() {
  const [items, setItems] = useState<Note[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const load = () => {
    setLoading(true)
    api.get('/notifications/', { params: { exclude: 'admin' } }).then(r => setItems(r.data.data.items)).catch(() => setError('Could not load notifications.')).finally(() => setLoading(false))
  }
  useEffect(load, [])

  const markRead = async (n: Note) => {
    if (!n.is_read) { await api.post(`/notifications/${n.id}/read`).catch(() => {}); setItems(xs => xs.map(x => x.id === n.id ? { ...x, is_read: true } : x)) }
    if (n.link) navigate(n.link)
  }
  const markAll = async () => {
    setBusy(true)
    try { await api.post('/notifications/read-all'); setItems(xs => xs.map(x => ({ ...x, is_read: true }))) } catch { setError('Failed to mark all as read.') } finally { setBusy(false) }
  }
  const remove = async (id: number) => {
    if (!confirm('Delete this notification?')) return
    try { await api.delete(`/notifications/${id}`); setItems(xs => xs.filter(x => x.id !== id)) } catch { setError('Failed to delete.') }
  }
  const unread = items.filter(i => !i.is_read).length
  useEffect(() => { window.dispatchEvent(new Event('notifications-changed')) }, [unread])

  return (
    <div>
      <PageHeader title="Notifications" subtitle={`${unread} unread`}
        action={<button onClick={markAll} disabled={busy || unread === 0} className="btn-secondary text-sm py-2"><CheckCheck size={16} />Mark all read</button>} />
      {error && <div className="bg-red-50 text-red-700 rounded-lg p-3 text-sm mb-4">{error}</div>}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-3">
          {loading ? <div className="flex justify-center py-10"><LoadingSpinner /></div>
            : items.length === 0 ? <div className="card text-center text-gray-500 py-10"><Bell className="mx-auto mb-2 opacity-30" size={32} />No notifications yet.</div>
            : items.map(n => {
              const Icon = ICONS[n.type] || Info
              return (
                <div key={n.id} className={`card flex items-start gap-3 ${n.is_read ? '' : 'border-green-300 bg-green-50/40'}`}>
                  <div className="p-2 rounded-lg bg-green-100 text-green-700 flex-shrink-0"><Icon size={18} /></div>
                  <button onClick={() => markRead(n)} className="flex-1 text-left">
                    <p className={`text-sm ${n.is_read ? 'text-gray-700' : 'font-semibold text-gray-900'}`}>{n.title}</p>
                    {n.body && <p className="text-sm text-gray-500 mt-0.5">{n.body}</p>}
                    <p className="text-xs text-gray-400 mt-1">{new Date(n.created_at).toLocaleString()}</p>
                  </button>
                  <button onClick={() => remove(n.id)} className="p-1.5 rounded hover:bg-red-50 text-red-400 hover:text-red-600" aria-label="Delete"><Trash2 size={16} /></button>
                </div>
              )
            })}
        </div>
        <div className="space-y-6"><DeliveryChannels onSent={load} /><NotificationPrefs /></div>
      </div>
    </div>
  )
}

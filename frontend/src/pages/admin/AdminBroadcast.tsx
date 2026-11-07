import { useCallback, useEffect, useState } from 'react'
import { Send, Users } from 'lucide-react'
import api from '../../services/api'
import { Panel, Btn, field, Notice, useNotice, PageTitle, errText } from '../../components/admin/ui'
import { BroadcastHistory, HistoryItem } from '../../components/admin/dashboard/BroadcastHistory'
import { DeliveryChannelsPanel, Channels } from '../../components/admin/dashboard/DeliveryChannelsPanel'

const LINKS = [
  { value: '', label: 'No link' },
  { value: '/dashboard/community', label: 'Community' },
  { value: '/dashboard/centres', label: 'Centres' },
  { value: '/dashboard/recycling', label: 'Recycling' },
  { value: '/dashboard/rewards', label: 'Rewards' },
  { value: '/dashboard/education', label: 'Education' },
]

export default function AdminBroadcast() {
  const notice = useNotice()
  const [title, setTitle] = useState('')
  const [body, setBody] = useState('')
  const [link, setLink] = useState('')
  const [audience, setAudience] = useState<'all' | 'city'>('all')
  const [city, setCity] = useState('')
  const [count, setCount] = useState<number | null>(null)
  const [countLoading, setCountLoading] = useState(false)
  const [sending, setSending] = useState(false)
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [channels, setChannels] = useState<Channels | null>(null)

  const loadHistory = useCallback(async () => {
    try {
      const res = await api.get('/admin/broadcast/history')
      setHistory(res.data.data)
    } catch { /* non-fatal */ }
  }, [])

  useEffect(() => {
    loadHistory()
    api.get('/notifications/channels').then(r => setChannels(r.data.data)).catch(() => {})
  }, [loadHistory])

  const fetchCount = useCallback((targetCity: string) => {
    setCountLoading(true)
    api.get('/admin/broadcast/preview', { params: targetCity ? { city: targetCity } : {} })
      .then(r => setCount(r.data.data.count))
      .catch(() => setCount(null))
      .finally(() => setCountLoading(false))
  }, [])

  useEffect(() => {
    if (audience === 'all') { fetchCount(''); return }
    const t = setTimeout(() => fetchCount(city), 400)
    return () => clearTimeout(t)
  }, [audience, city, fetchCount])

  const titleValid = title.trim().length >= 3 && title.trim().length <= 120
  const bodyValid = body.length <= 1000
  const cityValid = audience === 'all' || city.trim().length > 0
  const canSend = titleValid && bodyValid && cityValid && !sending

  const send = async () => {
    if (!canSend) return
    const n = count ?? 0
    if (!confirm(`Send to ${n} user${n === 1 ? '' : 's'}?`)) return
    setSending(true)
    notice.clear()
    try {
      const res = await api.post('/admin/broadcast', {
        title: title.trim(),
        body: body.trim() || undefined,
        link: link || undefined,
        city: audience === 'city' ? city.trim() : undefined,
      })
      notice.ok(res.data.message || 'Broadcast sent.')
      setTitle('')
      setBody('')
      setLink('')
      loadHistory()
    } catch (e) {
      notice.fail(errText(e, 'Failed to send broadcast.'))
    } finally {
      setSending(false)
    }
  }

  return (
    <div>
      <PageTitle title="Broadcast" subtitle="Send an announcement to users via in-app and browser push" />
      <Notice msg={notice.msg} />

      <div className="grid lg:grid-cols-3 gap-6">
        <Panel title="Compose" className="lg:col-span-2">
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium text-slate-700">Title</label>
              <input className={field} value={title} onChange={e => setTitle(e.target.value)} maxLength={120} placeholder="e.g. New recycling centre open in your area" />
              {!titleValid && title.length > 0 && <p className="text-xs text-rose-600 mt-1">Title must be 3–120 characters.</p>}
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700">Message</label>
              <textarea className={`${field} min-h-[100px]`} value={body} onChange={e => setBody(e.target.value)} maxLength={1000} placeholder="Optional details…" />
              <p className="text-xs text-slate-400 mt-1 text-right">{body.length}/1000</p>
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700">In-app link (optional)</label>
              <select className={field} value={link} onChange={e => setLink(e.target.value)}>
                {LINKS.map(l => <option key={l.value} value={l.value}>{l.label}</option>)}
              </select>
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700 block mb-1.5">Audience</label>
              <div className="flex flex-wrap items-center gap-3">
                <label className="flex items-center gap-1.5 text-sm text-slate-700">
                  <input type="radio" checked={audience === 'all'} onChange={() => setAudience('all')} /> All users
                </label>
                <label className="flex items-center gap-1.5 text-sm text-slate-700">
                  <input type="radio" checked={audience === 'city'} onChange={() => setAudience('city')} /> One city
                </label>
                {audience === 'city' && (
                  <input className={`${field} max-w-xs`} value={city} onChange={e => setCity(e.target.value)} placeholder="City name" />
                )}
              </div>
            </div>
            <div className="flex items-center justify-between pt-2 border-t border-slate-100">
              <span className="text-sm text-slate-600 flex items-center gap-1.5">
                <Users size={16} />
                {countLoading ? 'Calculating…' : count != null ? `${count} recipient${count === 1 ? '' : 's'}` : 'Unknown audience size'}
              </span>
              <Btn tone="primary" onClick={send} disabled={!canSend}>
                <Send size={16} /> {sending ? 'Sending…' : 'Send'}
              </Btn>
            </div>
          </div>
        </Panel>

        <DeliveryChannelsPanel channels={channels} />
      </div>

      <Panel title="History" className="mt-6">
        <BroadcastHistory history={history} />
      </Panel>
    </div>
  )
}

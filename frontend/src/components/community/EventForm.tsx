import { useState } from 'react'
import { CalendarPlus } from 'lucide-react'
import api from '../../services/api'
import { CleanupEvent, errMsg } from './types'

const EMPTY = { title: '', description: '', city: '', address: '', start_at: '', end_at: '', max_participants: '' }

export default function EventForm({ onCreated }: { onCreated: (e: CleanupEvent) => void }) {
  const [f, setF] = useState(EMPTY)
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null)
  const set = (k: keyof typeof EMPTY) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => setF({ ...f, [k]: e.target.value })

  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setMsg(null)
    try {
      const r = await api.post('/community/events/', { ...f, max_participants: f.max_participants ? Number(f.max_participants) : null })
      onCreated(r.data.data); setF(EMPTY); setMsg({ ok: true, text: 'Event created. People in your city have been notified.' })
    } catch (err) { setMsg({ ok: false, text: errMsg(err, 'Could not create event.') }) } finally { setBusy(false) }
  }

  return (
    <form onSubmit={submit} className="card space-y-3 h-fit">
      <h3 className="font-semibold text-gray-900 flex items-center gap-2"><CalendarPlus size={18} />Organise a cleanup</h3>
      <input value={f.title} onChange={set('title')} maxLength={120} placeholder="Event title" className="input-field" required />
      <textarea value={f.description} onChange={set('description')} rows={3} placeholder="What will you do? What should people bring?" className="input-field" />
      <input value={f.city} onChange={set('city')} placeholder="City" className="input-field" required />
      <input value={f.address} onChange={set('address')} placeholder="Meeting point / address" className="input-field" />
      <div className="grid grid-cols-2 gap-2">
        <label className="text-xs text-gray-600">Starts<input type="datetime-local" value={f.start_at} onChange={set('start_at')} className="input-field mt-1" required /></label>
        <label className="text-xs text-gray-600">Ends<input type="datetime-local" value={f.end_at} onChange={set('end_at')} className="input-field mt-1" required /></label>
      </div>
      <input type="number" min={1} value={f.max_participants} onChange={set('max_participants')} placeholder="Max participants (optional)" className="input-field" />
      {msg && <p className={`text-sm ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.text}</p>}
      <button type="submit" disabled={busy} className="btn-primary w-full justify-center">{busy ? 'Creating...' : 'Create event'}</button>
    </form>
  )
}

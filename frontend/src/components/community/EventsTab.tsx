import { useEffect, useState } from 'react'
import { MapPin, Clock, Users } from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../shared/LoadingSpinner'
import EventForm from './EventForm'
import ReportButton from './ReportButton'
import { CleanupEvent, errMsg } from './types'

export default function EventsTab() {
  const [events, setEvents] = useState<CleanupEvent[]>([])
  const [city, setCity] = useState('')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<number | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const t = setTimeout(() => {
      setLoading(true)
      api.get(`/community/events/${city.trim() ? `?city=${encodeURIComponent(city.trim())}` : ''}`)
        .then(r => setEvents(r.data.data)).catch(() => setError('Could not load events.')).finally(() => setLoading(false))
    }, 300)
    return () => clearTimeout(t)
  }, [city])

  const act = async (ev: CleanupEvent, kind: 'join' | 'leave' | 'cancel') => {
    if (kind === 'cancel' && !confirm('Cancel this event for everyone?')) return
    setBusy(ev.id); setError('')
    try {
      const r = kind === 'join' ? await api.post(`/community/events/${ev.id}/rsvp`)
        : kind === 'leave' ? await api.delete(`/community/events/${ev.id}/rsvp`)
        : await api.post(`/community/events/${ev.id}/cancel`)
      setEvents(es => es.map(x => x.id === ev.id ? r.data.data : x))
    } catch (e) { setError(errMsg(e, 'Action failed.')) } finally { setBusy(null) }
  }

  return (
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-4">
        <input value={city} onChange={e => setCity(e.target.value)} placeholder="Filter by city..." className="input-field max-w-xs" />
        {error && <p className="text-sm text-red-600">{error}</p>}
        {loading ? <div className="flex justify-center py-10"><LoadingSpinner /></div>
          : events.length === 0 ? <div className="card text-center text-gray-500 py-10">No upcoming cleanup events{city ? ` in ${city}` : ''}. Organise one!</div>
          : events.map(ev => (
            <div key={ev.id} className={`card ${ev.status === 'cancelled' ? 'opacity-60' : ''}`}>
              <div className="flex items-start justify-between gap-2">
                <h3 className="font-semibold text-gray-900">{ev.title}</h3>
                {ev.status === 'cancelled' && <span className="badge bg-red-100 text-red-700">Cancelled</span>}
              </div>
              {ev.description && <p className="text-sm text-gray-600 mt-1">{ev.description}</p>}
              <div className="text-sm text-gray-500 mt-2 space-y-1">
                <p className="flex items-center gap-1.5"><Clock size={14} />{new Date(ev.start_at).toLocaleString()} – {new Date(ev.end_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</p>
                <p className="flex items-center gap-1.5"><MapPin size={14} />{[ev.address, ev.city].filter(Boolean).join(', ')}</p>
                <p className="flex items-center gap-1.5"><Users size={14} />{ev.rsvp_count}{ev.max_participants ? ` / ${ev.max_participants}` : ''} going</p>
              </div>
              {ev.status === 'scheduled' && (
                <div className="flex flex-wrap items-center gap-2 mt-3">
                  {ev.rsvped_by_me ? <button onClick={() => act(ev, 'leave')} disabled={busy === ev.id} className="btn-secondary text-sm py-1.5">Cancel my RSVP</button>
                    : <button onClick={() => act(ev, 'join')} disabled={busy === ev.id || ev.is_full} className="btn-primary text-sm py-1.5">{ev.is_full ? 'Event full' : "I'll join"}</button>}
                  {ev.is_mine ? <button onClick={() => act(ev, 'cancel')} disabled={busy === ev.id} className="text-sm text-red-600 hover:underline">Cancel event</button> : <ReportButton itemType="event" itemId={ev.id} />}
                </div>
              )}
            </div>
          ))}
      </div>
      <EventForm onCreated={ev => setEvents(es => [ev, ...es])} />
    </div>
  )
}

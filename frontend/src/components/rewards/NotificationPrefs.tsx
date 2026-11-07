import { useEffect, useState } from 'react'
import api from '../../services/api'

export interface Prefs { leaderboard_opt_in: boolean; notify_achievements: boolean; notify_challenges: boolean; notify_daily_reminder: boolean; notify_events: boolean; notify_info: boolean }

const LABELS: [keyof Prefs, string][] = [
  ['notify_daily_reminder', 'Daily recycling reminders'],
  ['notify_challenges', 'Recycling challenges'],
  ['notify_achievements', 'New achievements & badges'],
  ['notify_events', 'Nearby cleanup / collection events'],
  ['notify_info', 'Important recycling information'],
]

export default function NotificationPrefs() {
  const [prefs, setPrefs] = useState<Prefs | null>(null)
  const [saving, setSaving] = useState<string | null>(null)
  const [msg, setMsg] = useState('')

  useEffect(() => { api.get('/rewards/preferences').then(r => setPrefs(r.data.data)).catch(() => setMsg('Could not load preferences.')) }, [])

  const toggle = async (key: keyof Prefs) => {
    if (!prefs) return
    const next = { ...prefs, [key]: !prefs[key] }
    setSaving(key); setMsg('')
    try { const r = await api.put('/rewards/preferences', { [key]: next[key] }); setPrefs(r.data.data || next); setMsg('Preferences saved.') }
    catch { setMsg('Failed to save preference.') }
    finally { setSaving(null) }
  }

  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900 mb-3">Notification preferences</h3>
      {!prefs ? <p className="text-sm text-gray-500">{msg || 'Loading...'}</p> : (
        <div className="space-y-2">
          {LABELS.map(([key, label]) => (
            <label key={key} className="flex items-center justify-between gap-3 py-1.5 cursor-pointer">
              <span className="text-sm text-gray-700">{label}</span>
              <input type="checkbox" className="h-4 w-4 accent-green-700" checked={!!prefs[key]} disabled={saving === key} onChange={() => toggle(key)} />
            </label>
          ))}
        </div>
      )}
      {msg && prefs && <p className={`text-xs mt-2 ${msg.startsWith('Failed') ? 'text-red-600' : 'text-green-700'}`}>{msg}</p>}
      <p className="text-xs text-gray-400 mt-3">These choose which kinds of notification you get, on every channel you switched on above.</p>
    </div>
  )
}

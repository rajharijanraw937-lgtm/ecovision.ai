import { useEffect, useState } from 'react'
import { Medal, ShieldCheck } from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../shared/LoadingSpinner'
import { LeaderEntry } from './types'

export default function Leaderboard() {
  const [period, setPeriod] = useState<'30d' | 'all'>('30d')
  const [rows, setRows] = useState<LeaderEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [optIn, setOptIn] = useState<boolean | null>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => { api.get('/rewards/preferences').then(r => setOptIn(!!r.data.data.leaderboard_opt_in)).catch(() => {}) }, [])
  useEffect(() => {
    setLoading(true); setError('')
    api.get(`/rewards/leaderboard?period=${period}`).then(r => setRows(r.data.data.entries || []))
      .catch(() => setError('Could not load leaderboard.')).finally(() => setLoading(false))
  }, [period, optIn])

  const toggleOptIn = async () => {
    setSaving(true)
    try { const r = await api.put('/rewards/preferences', { leaderboard_opt_in: !optIn }); setOptIn(!!r.data.data.leaderboard_opt_in) }
    catch { setError('Failed to update your leaderboard setting.') } finally { setSaving(false) }
  }

  return (
    <div className="card">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <h3 className="font-semibold text-gray-900 flex items-center gap-2"><Medal size={18} className="text-yellow-600" />Leaderboard</h3>
        <div className="flex gap-1">
          {(['30d', 'all'] as const).map(p => (
            <button key={p} onClick={() => setPeriod(p)} className={`px-3 py-1 rounded-full text-xs font-medium ${period === p ? 'bg-green-700 text-white' : 'bg-gray-100 text-gray-600'}`}>
              {p === '30d' ? 'Last 30 days' : 'All time'}
            </button>
          ))}
        </div>
      </div>
      <div className="flex items-start gap-3 bg-blue-50 rounded-lg p-3 mb-4">
        <ShieldCheck size={18} className="text-blue-600 flex-shrink-0 mt-0.5" />
        <div className="flex-1 text-sm text-blue-800">
          Only users who opt in are shown, as first name + last initial. Emails are never shown.
          <label className="flex items-center gap-2 mt-2 font-medium cursor-pointer">
            <input type="checkbox" className="h-4 w-4 accent-green-700" checked={!!optIn} disabled={optIn === null || saving} onChange={toggleOptIn} />
            Show me on the leaderboard
          </label>
        </div>
      </div>
      {error && <p className="text-sm text-red-600 mb-2">{error}</p>}
      {loading ? <div className="flex justify-center py-6"><LoadingSpinner /></div>
        : rows.length === 0 ? <p className="text-sm text-gray-500 text-center py-6">No one has joined the leaderboard for this period yet.</p>
        : (
          <ol className="divide-y divide-gray-100">
            {rows.map(r => (
              <li key={r.rank} className="flex items-center gap-3 py-2">
                <span className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold ${r.rank <= 3 ? 'bg-yellow-100 text-yellow-800' : 'bg-gray-100 text-gray-600'}`}>{r.rank}</span>
                <span className="flex-1 text-sm text-gray-800">{r.display_name}</span>
                <span className="text-sm font-semibold text-green-700">{r.points} pts</span>
              </li>
            ))}
          </ol>
        )}
    </div>
  )
}

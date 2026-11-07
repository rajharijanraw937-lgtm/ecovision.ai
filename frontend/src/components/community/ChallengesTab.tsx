import { useEffect, useState } from 'react'
import { Users, Target } from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../shared/LoadingSpinner'
import { CommunityChallenge, errMsg } from './types'

export default function ChallengesTab() {
  const [rows, setRows] = useState<CommunityChallenge[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<number | null>(null)
  const [error, setError] = useState('')

  useEffect(() => { api.get('/community/challenges/').then(r => setRows(r.data.data)).catch(() => setError('Could not load challenges.')).finally(() => setLoading(false)) }, [])

  const toggle = async (c: CommunityChallenge) => {
    setBusy(c.id); setError('')
    try {
      const r = c.joined ? await api.delete(`/community/challenges/${c.id}/join`) : await api.post(`/community/challenges/${c.id}/join`)
      setRows(rs => rs.map(x => x.id === c.id ? r.data.data : x))
    } catch (e) { setError(errMsg(e, 'Action failed.')) } finally { setBusy(null) }
  }

  if (loading) return <div className="flex justify-center py-10"><LoadingSpinner /></div>
  return (
    <div className="space-y-4">
      {error && <p className="text-sm text-red-600">{error}</p>}
      {rows.length === 0 && <div className="card text-center text-gray-500 py-10">No active community challenges right now. Admins can create them from the Moderation panel.</div>}
      <div className="grid md:grid-cols-2 gap-4">
        {rows.map(c => {
          const pct = Math.min(100, Math.round((c.progress / c.target_count) * 100))
          return (
            <div key={c.id} className="card">
              <div className="flex items-start justify-between gap-2 mb-1">
                <h3 className="font-semibold text-gray-900 flex items-center gap-2"><Target size={16} className="text-green-700" />{c.title}</h3>
                {c.target_category && <span className="badge bg-green-100 text-green-700 capitalize">{c.target_category}</span>}
              </div>
              {c.description && <p className="text-sm text-gray-600 mb-2">{c.description}</p>}
              <div className="h-2.5 bg-gray-100 rounded-full mb-1"><div className="h-2.5 bg-green-500 rounded-full" style={{ width: `${pct}%` }} /></div>
              <p className="text-xs text-gray-500 mb-3">{c.progress} / {c.target_count} confident detections by participants · ends {new Date(c.end_date).toLocaleDateString()}</p>
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500 flex items-center gap-1"><Users size={13} />{c.participant_count} participant{c.participant_count === 1 ? '' : 's'}</span>
                <button onClick={() => toggle(c)} disabled={busy === c.id} className={c.joined ? 'btn-secondary text-sm py-1.5' : 'btn-primary text-sm py-1.5'}>{busy === c.id ? '...' : c.joined ? 'Leave' : 'Join challenge'}</button>
              </div>
            </div>
          )
        })}
      </div>
      <p className="text-xs text-gray-400">Progress counts only real, confident AI detections made by participants during the challenge dates.</p>
    </div>
  )
}

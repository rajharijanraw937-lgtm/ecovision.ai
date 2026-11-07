import { useEffect, useState } from 'react'
import { Trash2 } from 'lucide-react'
import api from '../../services/api'
import { CommunityChallenge, errMsg } from './types'

export default function ChallengeAdminList({ refreshKey }: { refreshKey: number }) {
  const [rows, setRows] = useState<CommunityChallenge[]>([])
  const [msg, setMsg] = useState('')
  const load = () => api.get('/community/challenges/').then(r => setRows(r.data.data)).catch(() => setMsg('Could not load challenges.'))
  useEffect(() => { load() }, [refreshKey])

  const remove = async (c: CommunityChallenge) => {
    if (!confirm(`Delete challenge "${c.title}"? Participants will be removed.`)) return
    try { await api.delete(`/admin/community/challenges/${c.id}`); setMsg('Challenge deleted'); load() } catch (e) { setMsg(errMsg(e, 'Delete failed.')) }
  }

  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900 mb-2">Active challenges</h3>
      {msg && <p className="text-xs text-gray-600 mb-2">{msg}</p>}
      {rows.length === 0 ? <p className="text-sm text-gray-500">None yet.</p> : (
        <ul className="divide-y divide-gray-100">
          {rows.map(c => (
            <li key={c.id} className="flex items-center justify-between py-2 text-sm">
              <span>{c.title} <span className="text-xs text-gray-400">({c.participant_count} joined · {c.progress}/{c.target_count})</span></span>
              <button onClick={() => remove(c)} className="text-red-500 hover:text-red-700 p-1" aria-label="Delete"><Trash2 size={14} /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

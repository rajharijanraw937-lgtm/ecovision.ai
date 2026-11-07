import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../services/api'

interface Fb { id: number; prediction_id: number; predicted_category: string | null; correct_category: string; status: string; note: string | null; review_note: string | null; created_at: string; reviewed_at: string | null }
const BADGE: Record<string, [string, string]> = {
  new: ['Waiting for admin review', 'bg-amber-100 text-amber-800'], approved: ['Approved by admin', 'bg-green-100 text-green-800'], rejected: ['Rejected by admin', 'bg-red-100 text-red-700'],
}

/** AI prediction feedback: every correction I reported and whether an administrator has reviewed it. */
export default function CorrectionsPanel() {
  const [rows, setRows] = useState<Fb[] | null>(null)
  const [err, setErr] = useState('')
  useEffect(() => { api.get('/feedback/mine').then(r => setRows(r.data.data)).catch(() => setErr('Could not load your corrections.')) }, [])
  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900">My AI corrections</h3>
      <p className="text-sm text-gray-500 mb-3">Report a wrong result with "Was this wrong?" on any detection or in Prediction History.</p>
      {err && <p className="text-sm text-red-600">{err}</p>}
      {rows === null ? !err && <p className="text-sm text-gray-500">Loading…</p> : rows.length === 0 ? <p className="text-sm text-gray-500">You have not reported any wrong classifications yet.</p> : (
        <ul className="divide-y divide-gray-100">{rows.map(f => {
          const [label, cls] = BADGE[f.status] || [f.status, 'bg-gray-100 text-gray-700']
          return (
            <li key={f.id} className="py-3 text-sm">
              <div className="flex flex-wrap items-center gap-2">
                <span>AI said <b className="capitalize">{f.predicted_category || 'uncertain'}</b> → you said <b className="capitalize">{f.correct_category.replace('_', '-')}</b></span>
                <span className={`badge ${cls}`}>{label}</span>
                <span className="text-xs text-gray-400 ml-auto">{new Date(f.created_at).toLocaleDateString()}</span>
              </div>
              {f.review_note && <p className="text-gray-600 mt-1">Admin note: {f.review_note}</p>}
              <Link to={`/dashboard/history/${f.prediction_id}`} className="text-xs text-green-700 hover:underline">Open prediction</Link>
            </li>)
        })}</ul>)}
    </div>
  )
}

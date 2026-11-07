import { useEffect, useState } from 'react'
import { Info, History } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import RewardsOverview from '../components/rewards/RewardsOverview'
import Leaderboard from '../components/rewards/Leaderboard'
import { Summary, Challenges, LedgerEntry, REASONS } from '../components/rewards/types'

export default function Rewards() {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [challenges, setChallenges] = useState<Challenges | null>(null)
  const [history, setHistory] = useState<LedgerEntry[]>([])
  const [rules, setRules] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    // challenges first: fetching them can award a just-completed bonus, so the summary reflects it
    api.get('/rewards/challenges').then(r => setChallenges(r.data.data)).catch(() => {})
      .then(() => Promise.all([api.get('/rewards/summary'), api.get('/rewards/history'), api.get('/rewards/rules')]))
      .then(res => { if (!res) return; const [s, h, r] = res; setSummary(s.data.data); setHistory(h.data.data.items); setRules(r.data.data) })
      .catch(() => setError('Could not load your rewards.'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="flex justify-center py-12"><LoadingSpinner size="lg" /></div>
  if (error || !summary) return <div className="card text-red-600">{error || 'Could not load your rewards.'}</div>

  return (
    <div>
      <PageHeader title="Rewards" subtitle="Earn points for verified recycling actions, keep your streak and unlock badges" />
      <RewardsOverview s={summary} ch={challenges} />
      <div className="grid lg:grid-cols-2 gap-6 mt-6">
        <Leaderboard />
        <div className="card">
          <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2"><History size={18} />Reward history</h3>
          {history.length === 0 ? <p className="text-sm text-gray-500">No reward activity yet. Analyze a waste item to earn your first points.</p> : (
            <ul className="divide-y divide-gray-100">
              {history.map(h => (
                <li key={h.id} className="flex items-center justify-between py-2 text-sm">
                  <div><p className="text-gray-800">{REASONS[h.reason_code] || h.reason_code}</p><p className="text-xs text-gray-400">{new Date(h.created_at).toLocaleString()}</p></div>
                  <span className={`font-semibold ${h.points > 0 ? 'text-green-700' : 'text-gray-400'}`}>{h.points > 0 ? `+${h.points}` : h.points}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
      <div className="card mt-6">
        <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2"><Info size={18} />How points work</h3>
        <ul className="space-y-2 text-sm text-gray-600 list-disc list-inside">{Object.values(rules).map(r => <li key={r}>{r}</li>)}</ul>
      </div>
    </div>
  )
}

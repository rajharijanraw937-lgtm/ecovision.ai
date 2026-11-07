import { Star, Trophy } from 'lucide-react'
import { Link } from 'react-router-dom'

export interface Reward { points_awarded: number; reason: string | null; new_badges?: { name?: string; code?: string }[] | string[] }

export default function RewardToast({ reward }: { reward: Reward }) {
  const badges = (reward.new_badges || []).map(b => (typeof b === 'string' ? b : b.name || b.code || ''))
  const earned = reward.points_awarded > 0
  return (
    <div className={`rounded-xl border p-3 text-sm flex items-start gap-3 ${earned ? 'bg-yellow-50 border-yellow-200' : 'bg-gray-50 border-gray-200'}`}>
      <Star size={18} className={earned ? 'text-yellow-600' : 'text-gray-400'} />
      <div className="flex-1">
        <p className={`font-semibold ${earned ? 'text-yellow-800' : 'text-gray-600'}`}>{earned ? `+${reward.points_awarded} points` : 'No points this time'}</p>
        {reward.reason && <p className="text-gray-600">{reward.reason}</p>}
        {badges.length > 0 && <p className="text-green-700 font-medium mt-1 flex items-center gap-1"><Trophy size={14} />New badge: {badges.join(', ')}</p>}
      </div>
      <Link to="/dashboard/rewards" className="text-green-700 font-semibold hover:underline whitespace-nowrap">Rewards →</Link>
    </div>
  )
}

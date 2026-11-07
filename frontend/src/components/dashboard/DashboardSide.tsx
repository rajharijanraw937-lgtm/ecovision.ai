import { Link } from 'react-router-dom'
import { Lightbulb, Trophy, Clock, ImageOff } from 'lucide-react'
import { useAuthImage } from '../../utils/authFiles'
import StatusBadge from '../history/StatusBadge'

export interface RecentItem { id: number; predicted_category: string; confidence: number | null; is_confident: boolean; created_at: string; status: string; image_filename?: string | null }

function Thumb({ item }: { item: RecentItem }) {
  const src = useAuthImage(item.image_filename ? `/history/${item.id}/image` : null)
  return <span className="w-11 h-11 rounded-lg bg-gray-100 overflow-hidden shrink-0 flex items-center justify-center">{src ? <img src={src} alt="" className="w-full h-full object-cover" /> : <ImageOff size={16} className="text-gray-300" />}</span>
}
export interface BadgeLite { code: string; name: string; earned_at: string }

export function TipCard({ tip }: { tip: string }) {
  return (
    <div className="card bg-gradient-to-br from-green-700 to-emerald-600 text-white">
      <p className="text-xs uppercase font-semibold opacity-80 flex items-center gap-1"><Lightbulb size={14} />Today's eco tip</p>
      <p className="mt-2 font-medium">{tip}</p>
    </div>
  )
}

export function RecentActivity({ items }: { items: RecentItem[] }) {
  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2"><Clock size={16} />Recent predictions</h3>
      {items.length === 0 ? <p className="text-sm text-gray-400">Nothing yet — <Link to="/dashboard/detect" className="text-green-700 underline">analyze your first item</Link>.</p> : (
        <ul className="divide-y divide-gray-100">
          {items.map(i => (
            <li key={i.id}>
              <Link to={`/dashboard/history/${i.id}`} className="flex items-center justify-between py-2 hover:bg-gray-50 -mx-2 px-2 rounded">
                <div className="flex items-center gap-3 min-w-0"><Thumb item={i} /><div className="min-w-0"><p className="text-sm font-medium capitalize">{i.is_confident ? i.predicted_category.replace('_', ' ') : 'Uncertain'}{i.confidence != null && <span className="text-gray-500 font-normal normal-case"> · {i.confidence}% confidence</span>}</p><p className="text-xs text-gray-400">{new Date(i.created_at).toLocaleString()}</p></div></div>
                <StatusBadge status={i.status} />
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export function Achievements({ badges }: { badges: BadgeLite[] | null }) {
  if (!badges) return null
  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2"><Trophy size={16} className="text-yellow-600" />Recent achievements</h3>
      {badges.length === 0 ? <p className="text-sm text-gray-400">No badges yet. Your first confident detection earns one!</p> : (
        <div className="flex flex-wrap gap-2">
          {[...badges].sort((a, b) => b.earned_at.localeCompare(a.earned_at)).slice(0, 6).map(b => <span key={b.code} className="badge bg-yellow-100 text-yellow-800 py-1.5"><Trophy size={12} className="mr-1" />{b.name}</span>)}
        </div>
      )}
      <Link to="/dashboard/rewards" className="text-sm text-green-700 font-semibold hover:underline inline-block mt-3">View rewards →</Link>
    </div>
  )
}

import { useEffect, useState } from 'react'
import { Leaf } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import { Series, fmtWeek } from '../components/dashboard/DashboardCharts'
import HomeHero from '../components/dashboard/home/HomeHero'
import HomeStats from '../components/dashboard/home/HomeStats'
import LatestDetection from '../components/dashboard/home/LatestDetection'
import { CategoryBreakdown, RecyclableSplit, RecyclingTrend } from '../components/dashboard/home/HomeCharts'
import { ImpactCard, ActionRow, ExploreRow } from '../components/dashboard/home/ImpactAndActions'
import { TipCard, RecentActivity, Achievements, RecentItem, BadgeLite } from '../components/dashboard/DashboardSide'

interface Dash {
  total: number; confident: number; recyclable: number; non_recyclable: number; special: number; recyclable_pct: number
  impact: { total_kg: number; co2e_kg: number; water_l: number | null; excluded_materials: string[] }
  weekly: Series[]; monthly: Series[]; recent: RecentItem[]; tip: string
  by_category: { category: string; count: number }[]; latest_tip: string | null
}
interface Rewards { points: number; streak_days: number; badges: BadgeLite[] }


export default function DashboardHome() {
  const { user } = useAuth()
  const [d, setD] = useState<Dash | null>(null)
  const [rw, setRw] = useState<Rewards | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/insights/dashboard').then(r => setD(r.data.data)).catch(() => setError('Could not load your dashboard.'))
    api.get('/rewards/summary').then(r => setRw(r.data.data)).catch(() => setRw(null))
  }, [])

  if (error) return <div className="card text-red-600">{error}</div>
  if (!d) return <div className="flex justify-center py-12"><LoadingSpinner size="lg" /></div>

  return (
    <div className="space-y-5">
      <HomeHero name={user?.profile?.full_name || 'there'} />
      <HomeStats {...d} points={rw ? rw.points : null} />
      <div className="grid lg:grid-cols-[1.25fr_1fr] gap-5">
        <LatestDetection item={d.recent[0]} tip={d.latest_tip} />
        <CategoryBreakdown byCategory={d.by_category} total={d.total} />
      </div>
      <div className="grid lg:grid-cols-3 gap-5">
        <RecyclableSplit recyclable={d.recyclable} total={d.total} pct={d.recyclable_pct} />
        <RecyclingTrend weekly={d.weekly} fmt={fmtWeek} />
        <ImpactCard co2e={d.impact.co2e_kg} water={d.impact.water_l} />
      </div>
      <ActionRow />
      <ExploreRow />
      <div className="grid lg:grid-cols-3 gap-5">
        <div className="space-y-5"><TipCard tip={d.tip} /><Achievements badges={rw ? rw.badges : null} /></div>
        <div className="lg:col-span-2"><RecentActivity items={d.recent} /></div>
      </div>
      <p className="text-xs text-gray-400 flex items-center gap-1"><Leaf size={12} />All figures come from your own analyses and logged weights.</p>
    </div>
  )
}

import { Layers, Recycle, Leaf, Cloud, Star, TrendingUp, Info, LucideIcon } from 'lucide-react'
import { ReactNode } from 'react'

interface Week { total: number }
interface Props {
  total: number; recyclable: number; recyclable_pct: number; weekly: Week[]
  impact: { total_kg: number; co2e_kg: number; excluded_materials: string[] }; points: number | null
}

function Tile({ icon: Icon, tint, label, value, sub }: { icon: LucideIcon; tint: string; label: ReactNode; value: ReactNode; sub?: ReactNode }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex gap-3 items-start">
      <div className={`p-2.5 rounded-xl ${tint}`}><Icon size={24} /></div>
      <div className="min-w-0">
        <p className="text-sm text-gray-600 font-medium">{label}</p>
        <p className="text-2xl font-extrabold text-gray-900 leading-tight mt-0.5">{value}</p>
        {sub && <p className="text-xs text-gray-500 mt-1">{sub}</p>}
      </div>
    </div>
  )
}

/** Real week-over-week change of analyses; nothing shown when there is no previous week to compare. */
function weekChange(weekly: Week[]) {
  const [prev, cur] = [weekly[weekly.length - 2]?.total ?? 0, weekly[weekly.length - 1]?.total ?? 0]
  if (!prev) return cur ? `${cur} this week` : 'No analyses this week'
  const pct = Math.round(((cur - prev) / prev) * 100)
  return <span className="inline-flex items-center gap-1"><TrendingUp size={12} className={pct >= 0 ? 'text-green-600' : 'text-red-500 rotate-180'} />{pct >= 0 ? '+' : ''}{pct}% vs last week</span>
}

export default function HomeStats({ total, recyclable, recyclable_pct, weekly, impact, points }: Props) {
  return (
    <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
      <Tile icon={Layers} tint="bg-green-50 text-green-700" label="Waste Analyzed" value={total} sub={weekChange(weekly)} />
      <Tile icon={Recycle} tint="bg-green-50 text-green-700" label="Recyclable" value={`${recyclable_pct}%`} sub={`${recyclable} of ${total} items`} />
      <Tile icon={Leaf} tint="bg-green-50 text-green-700" label="Recycled (Logged)" value={`${impact.total_kg} kg`} sub="weights you logged" />
      <Tile icon={Cloud} tint="bg-sky-50 text-sky-700" value={`${impact.co2e_kg} kg`} sub="≈ EPA WARM factors"
        label={<span className="flex items-center gap-1" title={`Estimate from your logged weights and US EPA WARM v16 factors.${impact.excluded_materials.length ? ` Excluded (no verified factor): ${impact.excluded_materials.join(', ')}.` : ''}`}>Est. CO₂e Avoided <Info size={13} className="text-gray-400" /></span>} />
      <Tile icon={Star} tint="bg-amber-50 text-amber-600" label="Reward Points" value={points ?? '—'} sub={points == null ? 'Could not load' : undefined} />
    </div>
  )
}

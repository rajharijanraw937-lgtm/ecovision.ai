import { Users, UserPlus, Activity, Layers, AlertTriangle, Target, LucideIcon } from 'lucide-react'
import { ReactNode } from 'react'

export interface Kpis { users: number; new_users_30d: number; active_users_7d: number; predictions: number; predictions_today: number; uncertain_rate_30d: number }

function Tile({ icon: Icon, tint, label, value, sub }: { icon: LucideIcon; tint: string; label: string; value: ReactNode; sub: ReactNode }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex gap-3 items-start">
      <div className={`p-2.5 rounded-xl ${tint}`}><Icon size={24} /></div>
      <div className="min-w-0">
        <p className="text-sm text-gray-600 font-medium">{label}</p>
        <p className="text-2xl font-extrabold text-gray-900 leading-tight mt-0.5">{value}</p>
        <div className="text-xs text-gray-500 mt-1">{sub}</div>
      </div>
    </div>
  )
}

export default function AdminKpis({ k, model }: { k: Kpis; model: { version: string; accuracy: number | null } | null }) {
  const pctActive = k.users ? Math.round((k.active_users_7d / k.users) * 100) : 0
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-4">
      <Tile icon={Users} tint="bg-green-50 text-green-700" label="Total Users" value={k.users} sub={`+${k.new_users_30d} in last 30 days`} />
      <Tile icon={UserPlus} tint="bg-green-50 text-green-700" label="New Users" value={k.new_users_30d} sub="last 30 days" />
      <Tile icon={Activity} tint="bg-green-50 text-green-700" label="Active Users" value={k.active_users_7d} sub={`${pctActive}% of total · 7 days`} />
      <Tile icon={Layers} tint="bg-green-50 text-green-700" label="AI Predictions" value={k.predictions} sub={`${k.predictions_today} today`} />
      <Tile icon={AlertTriangle} tint="bg-amber-50 text-amber-600" label="Uncertain Rate" value={`${k.uncertain_rate_30d}%`} sub="low confidence · 30 days" />
      <Tile icon={Target} tint="bg-green-50 text-green-700" label="Model Accuracy" value={model?.accuracy != null ? `${(model.accuracy * 100).toFixed(1)}%` : '—'}
        sub={model ? <span className="inline-block rounded-md bg-green-100 text-green-800 font-semibold px-1.5">v{model.version}</span> : 'No active model'} />
    </div>
  )
}

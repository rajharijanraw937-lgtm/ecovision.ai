import { Layers, AlertTriangle, Activity, UserPlus, Scale, Leaf } from 'lucide-react'
import { Kpi } from '../ui'
import { Totals } from './types'

export default function KpiRow({ totals, activeUsers, co2eKg }: { totals: Totals; activeUsers: number; co2eKg: number }) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-4">
      <Kpi icon={Layers} label="Predictions" value={totals.predictions} tone="green" />
      <Kpi icon={AlertTriangle} label="Uncertain Rate" value={`${totals.uncertain_rate}%`} tone="amber" hint={`${totals.uncertain} uncertain`} />
      <Kpi icon={Activity} label="Active Users" value={activeUsers} tone="sky" />
      <Kpi icon={UserPlus} label="New Users" value={totals.signups} tone="emerald" />
      <Kpi icon={Scale} label="Recycled" value={`${+totals.recycled_kg.toFixed(2)} kg`} tone="green" />
      <Kpi icon={Leaf} label="Est. CO2e Avoided" value={`${+co2eKg.toFixed(2)} kg`} tone="emerald" hint="estimate" />
    </div>
  )
}

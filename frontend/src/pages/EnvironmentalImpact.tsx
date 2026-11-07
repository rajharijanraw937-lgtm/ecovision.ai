import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { Scale, Leaf, Zap, Droplets } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import StatCard from '../components/shared/StatCard'
import ImpactFunnel from '../components/impact/ImpactFunnel'
import Methodology, { Method } from '../components/impact/Methodology'
import { LogWeight, GoalCard } from '../components/impact/ImpactForms'
import { fmtMonth } from '../components/dashboard/DashboardCharts'

interface Mat { material: string; weight_kg: number; co2e_kg: number | null; excluded: boolean }
interface Impact {
  total_kg: number; entries: number; co2e_kg: number; co2e_basis_kg: number; excluded_materials: string[]; materials: Mat[]
  monthly: { month: string; kg: number; co2e_kg: number }[]; goal: { monthly_kg_goal: number | null; this_month_kg: number }; methodology: Method
}

export default function EnvironmentalImpact() {
  const [d, setD] = useState<Impact | null>(null)
  const [error, setError] = useState('')
  const load = () => api.get('/environmental/impact').then(r => setD(r.data.data)).catch(() => setError('Could not load impact data.'))
  useEffect(() => { load() }, [])

  if (error) return <div className="card text-red-600">{error}</div>
  if (!d) return <div className="flex justify-center py-12"><LoadingSpinner size="lg" /></div>

  return (
    <div className="space-y-6">
      <PageHeader title="My Impact" subtitle="Estimated from the weights you log — every figure is an estimate" />
      <ImpactFunnel loggedKg={d.total_kg} loggedEntries={d.entries} />
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Total recycled (logged)" value={`${d.total_kg} kg`} icon={Scale} />
        <StatCard title="Est. CO2e avoided" value={`${d.co2e_kg} kg`} icon={Leaf} color="green" subtitle={`from ${d.co2e_basis_kg} kg with verified factors`} />
        <StatCard title="Energy saved" value="Not available" icon={Zap} color="gray" subtitle="No verified factor" />
        <StatCard title="Water saved" value="Not available" icon={Droplets} color="gray" subtitle="No verified factor" />
      </div>
      {d.excluded_materials.length > 0 && <p className="text-sm bg-yellow-50 text-yellow-800 rounded-lg p-3">Not included in CO2e (no verified factor): {d.excluded_materials.join(', ')}.</p>}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card lg:col-span-2">
          <h3 className="font-semibold text-gray-900 mb-3">Monthly impact (last 12 months)</h3>
          {d.monthly.some(m => m.kg > 0) ? (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={d.monthly}>
                <XAxis dataKey="month" tickFormatter={fmtMonth} tick={{ fontSize: 11 }} /><YAxis tick={{ fontSize: 11 }} />
                <Tooltip labelFormatter={v => fmtMonth(String(v))} /><Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="kg" name="Recycled (kg)" fill="#86efac" radius={[4, 4, 0, 0]} />
                <Bar dataKey="co2e_kg" name="Est. CO2e avoided (kg)" fill="#15803d" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <p className="text-sm text-gray-400 text-center py-12">Log a weight (or add a weight to a history record) to see your impact.</p>}
        </div>
        <GoalCard goal={d.goal.monthly_kg_goal} current={d.goal.this_month_kg} onChange={load} />
      </div>
      {d.materials.length > 0 && (
        <div className="card">
          <h3 className="font-semibold text-gray-900 mb-3">By material</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {d.materials.map(m => <div key={m.material} className="rounded-lg bg-gray-50 p-3"><p className="text-sm capitalize font-medium">{m.material}</p><p className="text-lg font-bold">{m.weight_kg} kg</p>
              <p className="text-xs text-gray-500">{m.excluded ? 'CO2e: not available' : `≈ ${m.co2e_kg} kg CO2e avoided`}</p></div>)}
          </div>
        </div>
      )}
      <div className="grid lg:grid-cols-2 gap-6"><LogWeight onChange={load} /><Methodology m={d.methodology} /></div>
    </div>
  )
}

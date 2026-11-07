import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, BarChart, Bar, XAxis, YAxis, Legend } from 'recharts'
import { PieChart as PieIcon, BarChart3, LineChart } from 'lucide-react'
import { ReactNode } from 'react'

const CAT_COLORS: Record<string, string> = { plastic: '#16a34a', paper: '#3b82f6', cardboard: '#a16207', metal: '#f59e0b', glass: '#8b5cf6', organic: '#65a30d', textile: '#ec4899', battery: '#ef4444', rubber: '#0f766e', trash: '#6b7280', uncertain: '#cbd5e1', other: '#9ca3af' }

export function Card({ icon, title, right, children }: { icon: ReactNode; title: string; right?: ReactNode; children: ReactNode }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
      <div className="flex items-center gap-2 mb-3">{icon}<h3 className="text-lg font-bold text-gray-900">{title}</h3><div className="ml-auto">{right}</div></div>
      {children}
    </div>
  )
}

function Donut({ data, center }: { data: { name: string; value: number; color: string }[]; center: ReactNode }) {
  return (
    <div className="relative w-44 h-44 shrink-0">
      <ResponsiveContainer><PieChart><Pie data={data} dataKey="value" innerRadius={52} outerRadius={80} paddingAngle={2} stroke="none">
        {data.map(d => <Cell key={d.name} fill={d.color} />)}</Pie><Tooltip /></PieChart></ResponsiveContainer>
      <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none text-center">{center}</div>
    </div>
  )
}

function LegendList({ rows, total }: { rows: { name: string; value: number; color: string }[]; total: number }) {
  return (
    <ul className="flex-1 space-y-2 text-sm min-w-0">{rows.map(r => (
      <li key={r.name} className="flex items-center gap-2"><span className="w-3 h-3 rounded-sm shrink-0" style={{ background: r.color }} /><span className="capitalize">{r.name}</span>
        <span className="ml-auto pl-2 text-gray-700 tabular-nums whitespace-nowrap">{((r.value / total) * 100).toFixed(1)}% ({r.value})</span></li>))}</ul>
  )
}

export function CategoryBreakdown({ byCategory, total, title = 'Waste Category Breakdown', period = 'All time' }: { byCategory: { category: string; count: number }[]; total: number; title?: string; period?: string }) {
  const sorted = [...byCategory].sort((a, b) => b.count - a.count)
  const top = sorted.slice(0, 4).map(c => ({ name: c.category.replace('_', ' '), value: c.count, color: CAT_COLORS[c.category] || CAT_COLORS.other }))
  const rest = sorted.slice(4).reduce((s, c) => s + c.count, 0)
  const rows = rest ? [...top, { name: 'other', value: rest, color: CAT_COLORS.other }] : top
  return (
    <Card icon={<PieIcon className="text-green-700" size={24} />} title={title} right={<span className="text-xs border rounded-lg px-2.5 py-1 text-gray-600 whitespace-nowrap">{period}</span>}>
      {!total ? <p className="text-sm text-gray-400 py-10 text-center">No analyses yet.</p> : (
        <div className="flex flex-col sm:flex-row items-center gap-5">
          <Donut data={rows} center={<><span className="text-3xl font-extrabold">{total}</span><span className="text-sm text-gray-500">Items</span></>} />
          <LegendList rows={rows} total={total} />
        </div>)}
    </Card>
  )
}

export function RecyclableSplit({ recyclable, total, pct }: { recyclable: number; total: number; pct: number }) {
  const rows = [{ name: 'Recyclable', value: recyclable, color: '#22c55e' }, { name: 'Not recyclable / unsure', value: total - recyclable, color: '#ef4444' }]
  return (
    <Card icon={<BarChart3 className="text-green-700" size={24} />} title="Recyclable vs Non-recyclable">
      {!total ? <p className="text-sm text-gray-400 py-10 text-center">No analyses yet.</p> : (
        <div className="flex flex-col sm:flex-row lg:flex-col xl:flex-row items-center gap-4">
          <Donut data={rows} center={<><span className="text-2xl font-extrabold">{pct}%</span><span className="text-xs text-gray-500">Recyclable</span></>} />
          <LegendList rows={rows} total={total} />
        </div>)}
    </Card>
  )
}

export function RecyclingTrend({ weekly, fmt }: { weekly: { week?: string; total: number; recyclable: number }[]; fmt: (v: string) => string }) {
  return (
    <Card icon={<LineChart className="text-green-700" size={24} />} title="Recycling Trend">
      {!weekly.some(w => w.total) ? <p className="text-sm text-gray-400 py-10 text-center">No activity in the last 8 weeks.</p> : (
        <ResponsiveContainer width="100%" height={190}>
          <BarChart data={weekly}>
            <XAxis dataKey="week" tickFormatter={fmt} tick={{ fontSize: 11 }} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} width={28} />
            <Tooltip labelFormatter={v => fmt(String(v))} /><Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} verticalAlign="top" />
            <Bar dataKey="recyclable" name="Recyclable (items)" fill="#15803d" radius={[4, 4, 0, 0]} />
            <Bar dataKey="total" name="Analyzed (items)" fill="#bbf7d0" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>)}
    </Card>
  )
}

import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend, BarChart, Bar, XAxis, YAxis } from 'recharts'

export interface Series { week?: string; month?: string; total: number; recyclable: number }

const SPLIT_COLORS = ['#16a34a', '#ef4444', '#f97316']

export function RecyclableDonut({ recyclable, non_recyclable, special }: { recyclable: number; non_recyclable: number; special: number }) {
  const data = [{ name: 'Recyclable', value: recyclable }, { name: 'Not recyclable', value: non_recyclable }, { name: 'Special (e-waste)', value: special }].filter(d => d.value > 0)
  if (!data.length) return <p className="text-sm text-gray-400 text-center py-10">No analyses yet.</p>
  return (
    <ResponsiveContainer width="100%" height={220}>
      <PieChart>
        <Pie data={data} dataKey="value" innerRadius={55} outerRadius={85} paddingAngle={2}>
          {data.map(d => <Cell key={d.name} fill={SPLIT_COLORS[['Recyclable', 'Not recyclable', 'Special (e-waste)'].indexOf(d.name)]} />)}
        </Pie>
        <Tooltip /><Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} />
      </PieChart>
    </ResponsiveContainer>
  )
}

export function SeriesBars({ data, xKey, fmt }: { data: Series[]; xKey: 'week' | 'month'; fmt: (v: string) => string }) {
  if (!data.some(d => d.total > 0)) return <p className="text-sm text-gray-400 text-center py-10">No activity in this period.</p>
  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={data}>
        <XAxis dataKey={xKey} tickFormatter={fmt} tick={{ fontSize: 11 }} />
        <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
        <Tooltip labelFormatter={v => fmt(String(v))} />
        <Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} />
        <Bar dataKey="total" name="All analyses" fill="#86efac" radius={[4, 4, 0, 0]} />
        <Bar dataKey="recyclable" name="Recyclable" fill="#15803d" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export const fmtWeek = (v: string) => new Date(v).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })
export const fmtMonth = (v: string) => new Date(`${v}-01`).toLocaleDateString(undefined, { month: 'short', year: '2-digit' })

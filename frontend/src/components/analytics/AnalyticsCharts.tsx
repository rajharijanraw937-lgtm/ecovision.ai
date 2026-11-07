import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend, LineChart, Line, XAxis, YAxis, BarChart, Bar } from 'recharts'

const COLORS = ['#166534', '#16a34a', '#4ade80', '#0ea5e9', '#6b7280', '#8b5cf6', '#f59e0b', '#ef4444', '#f97316', '#94a3b8']
const Empty = () => <p className="text-sm text-gray-400 text-center py-10">No data for this period.</p>

export function CategoryPie({ data }: { data: { category: string; count: number }[] }) {
  if (!data.length) return <Empty />
  return (
    <ResponsiveContainer width="100%" height={240}>
      <PieChart>
        <Pie data={data} dataKey="count" nameKey="category" outerRadius={85} label={({ category, percent }) => `${category} ${(percent * 100).toFixed(0)}%`}>
          {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
        </Pie>
        <Tooltip />
      </PieChart>
    </ResponsiveContainer>
  )
}

export function DailyLine({ data }: { data: { date: string; count: number }[] }) {
  if (!data.some(d => d.count)) return <Empty />
  return (
    <ResponsiveContainer width="100%" height={240}>
      <LineChart data={data}>
        <XAxis dataKey="date" tickFormatter={d => d.slice(5)} tick={{ fontSize: 11 }} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
        <Tooltip /><Line type="monotone" dataKey="count" name="Analyses" stroke="#166534" strokeWidth={2} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  )
}

export function SimpleBars({ data, x, bars }: { data: object[]; x: string; bars: { key: string; name: string; color: string }[] }) {
  if (!data.some(d => bars.some(b => (d as Record<string, number>)[b.key]))) return <Empty />
  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data}>
        <XAxis dataKey={x} tick={{ fontSize: 11 }} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} /><Tooltip />
        {bars.length > 1 && <Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} />}
        {bars.map(b => <Bar key={b.key} dataKey={b.key} name={b.name} fill={b.color} radius={[4, 4, 0, 0]} />)}
      </BarChart>
    </ResponsiveContainer>
  )
}

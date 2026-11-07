import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts'
import { Panel } from '../ui'
import { CategoryCount, SourceCount } from './types'

const PIE_COLORS = ['#16a34a', '#0ea5e9', '#f59e0b', '#ec4899', '#8b5cf6', '#6b7280']

export function TopCategoriesChart({ categories }: { categories: CategoryCount[] }) {
  return (
    <Panel title="Top Categories (confident predictions)">
      {!categories.length ? <p className="text-sm text-slate-400 text-center py-10">No confident predictions in this range.</p> : (
        <ResponsiveContainer width="100%" height={Math.max(180, categories.length * 32)}>
          <BarChart data={categories} layout="vertical" margin={{ left: 16 }}>
            <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
            <YAxis type="category" dataKey="category" width={90} tick={{ fontSize: 11 }} />
            <Tooltip /><Bar dataKey="count" name="Count" fill="#16a34a" radius={[0, 4, 4, 0]} />
          </BarChart>
        </ResponsiveContainer>)}
    </Panel>
  )
}

export function SourcesChart({ sources }: { sources: SourceCount[] }) {
  const total = sources.reduce((s, c) => s + c.count, 0)
  return (
    <Panel title="Prediction Sources">
      {!total ? <p className="text-sm text-slate-400 text-center py-10">No data in this range.</p> : (
        <ResponsiveContainer width="100%" height={200}>
          <PieChart>
            <Pie data={sources} dataKey="count" nameKey="source" innerRadius={48} outerRadius={78} paddingAngle={2} stroke="none">
              {sources.map((s, i) => <Cell key={s.source} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
            </Pie>
            <Tooltip /><Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} />
          </PieChart>
        </ResponsiveContainer>)}
    </Panel>
  )
}

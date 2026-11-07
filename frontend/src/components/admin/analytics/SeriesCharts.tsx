import { AreaChart, Area, BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { Panel } from '../ui'
import { SeriesPoint } from './types'

export function PredictionsChart({ series }: { series: SeriesPoint[] }) {
  return (
    <Panel title="Predictions vs Uncertain">
      {!series.length ? <p className="text-sm text-slate-400 text-center py-10">No data in this range.</p> : (
        <ResponsiveContainer width="100%" height={220}>
          <AreaChart data={series}>
            <XAxis dataKey="period" tick={{ fontSize: 11 }} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} width={28} />
            <Tooltip /><Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} />
            <Area type="monotone" dataKey="predictions" name="Predictions" stroke="#16a34a" fill="#bbf7d0" />
            <Area type="monotone" dataKey="uncertain" name="Uncertain" stroke="#f59e0b" fill="#fde68a" />
          </AreaChart>
        </ResponsiveContainer>)}
    </Panel>
  )
}

export function SignupsChart({ series }: { series: SeriesPoint[] }) {
  return (
    <Panel title="New Signups">
      {!series.length ? <p className="text-sm text-slate-400 text-center py-10">No data in this range.</p> : (
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={series}>
            <XAxis dataKey="period" tick={{ fontSize: 11 }} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} width={28} />
            <Tooltip /><Bar dataKey="signups" name="Signups" fill="#0ea5e9" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>)}
    </Panel>
  )
}

export function RecycledChart({ series }: { series: SeriesPoint[] }) {
  return (
    <Panel title="Recycled Weight Logged (kg)">
      {!series.length ? <p className="text-sm text-slate-400 text-center py-10">No data in this range.</p> : (
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={series}>
            <XAxis dataKey="period" tick={{ fontSize: 11 }} /><YAxis tick={{ fontSize: 11 }} width={34} />
            <Tooltip /><Bar dataKey="recycled_kg" name="kg" fill="#15803d" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>)}
    </Panel>
  )
}

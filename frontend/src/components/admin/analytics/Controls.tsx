import { Btn, field } from '../ui'
import { Granularity, RangeParams } from './types'

const toDateStr = (d: Date) => d.toISOString().slice(0, 10)

export function quickRange(days: number): { from: string; to: string } {
  const to = new Date()
  const from = new Date(to)
  from.setDate(from.getDate() - days + 1)
  return { from: toDateStr(from), to: toDateStr(to) }
}

export default function Controls({ params, onChange, onApply, loading }: {
  params: RangeParams
  onChange: (p: RangeParams) => void
  onApply: () => void
  loading: boolean
}) {
  const quick = (days: number) => onChange({ ...params, ...quickRange(days) })
  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 flex flex-wrap items-end gap-3">
      <label className="text-sm">
        <span className="block text-slate-500 mb-1">From</span>
        <input type="date" className={field} value={params.from} max={params.to} onChange={e => onChange({ ...params, from: e.target.value })} />
      </label>
      <label className="text-sm">
        <span className="block text-slate-500 mb-1">To</span>
        <input type="date" className={field} value={params.to} min={params.from} onChange={e => onChange({ ...params, to: e.target.value })} />
      </label>
      <label className="text-sm">
        <span className="block text-slate-500 mb-1">Granularity</span>
        <select className={field} value={params.granularity} onChange={e => onChange({ ...params, granularity: e.target.value as Granularity })}>
          <option value="day">Day</option>
          <option value="week">Week</option>
          <option value="month">Month</option>
        </select>
      </label>
      <div className="flex gap-1.5">
        <Btn tone="ghost" onClick={() => quick(7)}>7d</Btn>
        <Btn tone="ghost" onClick={() => quick(30)}>30d</Btn>
        <Btn tone="ghost" onClick={() => quick(90)}>90d</Btn>
        <Btn tone="ghost" onClick={() => quick(365)}>12m</Btn>
      </div>
      <Btn onClick={onApply} disabled={loading}>{loading ? 'Loading…' : 'Apply'}</Btn>
    </div>
  )
}

import { Panel } from '../ui'
import { Confusion } from './types'

/** Horizontal bar chart of the most common "AI said X, user said Y" pairs. */
export function ConfusionPanel({ confusions }: { confusions: Confusion[] }) {
  if (confusions.length === 0) return null
  const maxCount = Math.max(1, ...confusions.map(c => c.count))
  return (
    <Panel title="Most common mistakes" className="mb-5">
      <div className="space-y-2">
        {confusions.map((c, i) => (
          <div key={i} className="flex items-center gap-2 text-sm">
            <span className="w-40 text-slate-700 capitalize">{c.predicted} → {c.actual}</span>
            <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden"><div className="h-full bg-rose-500" style={{ width: `${(c.count / maxCount) * 100}%` }} /></div>
            <span className="w-10 text-right text-slate-500">×{c.count}</span>
          </div>
        ))}
      </div>
    </Panel>
  )
}

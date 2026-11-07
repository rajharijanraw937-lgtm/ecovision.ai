import { Panel, Tag } from '../ui'
import { DatasetSummary } from './types'

/** Per-class counts of corrections curated into ml/datasets/curated. Retraining is manual. */
export function DatasetSummaryPanel({ summary }: { summary: DatasetSummary | null }) {
  if (!summary) return null
  const classes = Object.entries(summary.counts)
  return (
    <Panel title="Curated dataset" className="mb-5">
      <p className="text-sm text-slate-500 mb-3">{summary.note}</p>
      {classes.length === 0 ? (
        <p className="text-sm text-slate-400">No images curated yet.</p>
      ) : (
        <div className="flex flex-wrap gap-2">
          {classes.map(([cat, count]) => (
            <Tag key={cat} tone="emerald"><span className="capitalize">{cat}</span>&nbsp;×{count}</Tag>
          ))}
          <Tag tone="slate">Total ×{summary.total}</Tag>
        </div>
      )}
    </Panel>
  )
}

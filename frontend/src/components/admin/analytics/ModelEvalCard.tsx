import { ReactNode } from 'react'
import { Panel, Tag } from '../ui'
import { ModelEvaluation } from './types'

const pct = (v: number | null) => v == null ? '—' : `${(v * 100).toFixed(1)}%`

export default function ModelEvalCard({ evalData }: { evalData: ModelEvaluation | null }) {
  return (
    <Panel title="Model Evaluation" action={evalData && <Tag tone="green">v{evalData.version}</Tag>}>
      {!evalData ? <p className="text-sm text-slate-400 text-center py-10">No evaluation on record for the active model.</p> : (
        <div className="grid grid-cols-2 gap-3 text-sm">
          <Stat label="Accuracy" value={pct(evalData.accuracy)} />
          <Stat label="Macro Precision" value={pct(evalData.macro_precision)} />
          <Stat label="Macro Recall" value={pct(evalData.macro_recall)} />
          <Stat label="Macro F1" value={pct(evalData.macro_f1)} />
          <Stat label="Test Set Size" value={evalData.test_size ?? '—'} />
          <Stat label="Evaluated At" value={evalData.evaluated_at ? new Date(evalData.evaluated_at).toLocaleDateString() : '—'} />
        </div>)}
    </Panel>
  )
}

function Stat({ label, value }: { label: string; value: ReactNode }) {
  return <div><p className="text-xs uppercase tracking-wide text-slate-500">{label}</p><p className="font-semibold text-slate-900">{value}</p></div>
}

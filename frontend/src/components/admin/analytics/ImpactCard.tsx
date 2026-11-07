import { Panel, Tag } from '../ui'
import { Impact } from './types'

export default function ImpactCard({ impact }: { impact: Impact }) {
  const included = impact.materials.filter(m => !m.excluded)
  return (
    <Panel title="Environmental Impact (estimate)">
      <p className="text-xs text-slate-500 mb-3">{impact.methodology}</p>
      <div className="flex gap-4 mb-3">
        <div><p className="text-xs uppercase tracking-wide text-slate-500">Total Weight</p><p className="text-xl font-bold text-slate-900">{impact.total_kg.toFixed(1)} kg</p></div>
        <div><p className="text-xs uppercase tracking-wide text-slate-500">Est. CO2e Avoided</p><p className="text-xl font-bold text-slate-900">{impact.co2e_kg.toFixed(1)} kg</p></div>
      </div>
      {included.length > 0 && (
        <ul className="text-sm space-y-1 mb-3">
          {included.map(m => (
            <li key={m.material} className="flex justify-between"><span className="capitalize text-slate-600">{m.material}</span>
              <span className="tabular-nums text-slate-900">{m.weight_kg.toFixed(1)} kg · {m.co2e_kg?.toFixed(1)} kg CO2e</span></li>
          ))}
        </ul>
      )}
      {impact.excluded_materials.length > 0 && (
        <div className="flex flex-wrap gap-1.5 items-center">
          <span className="text-xs text-slate-500">Excluded (no verified factor):</span>
          {impact.excluded_materials.map(m => <Tag key={m} tone="amber">{m}</Tag>)}
        </div>
      )}
    </Panel>
  )
}

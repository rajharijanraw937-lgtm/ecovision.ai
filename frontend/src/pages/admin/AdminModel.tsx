import { useEffect, useState } from 'react'
import { Cpu, Target, Layers, Database, Rocket } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Panel, Kpi, Btn, Tag, Notice, useNotice, Empty, errText } from '../../components/admin/ui.tsx'
import { ModelData, ModelVersion } from '../../components/admin/content/types'
import EvaluationReport from '../../components/admin/model/EvaluationReport'

const pct = (v: number | null | undefined) => (v == null ? '—' : `${(v * 100).toFixed(1)}%`)

export default function AdminModel() {
  const [data, setData] = useState<ModelData | null>(null)
  const [loading, setLoading] = useState(true)
  const [activating, setActivating] = useState<number | null>(null)
  const notice = useNotice()

  const load = () => {
    setLoading(true)
    api.get('/admin/model').then(r => setData(r.data.data)).catch(() => notice.fail('Could not load model data')).finally(() => setLoading(false))
  }
  useEffect(load, [])

  const activate = async (v: ModelVersion) => {
    if (!confirm(`Switch all new predictions to ${v.version}?`)) return
    setActivating(v.id)
    try {
      const r = await api.post(`/admin/model/${v.id}/activate`)
      notice.ok(r.data.message || `${v.version} is now live`)
      load()
    } catch (e) { notice.fail(errText(e, 'Could not activate this version')) } finally { setActivating(null) }
  }

  if (loading || !data) return <div><PageTitle title="Model" /><Empty>Loading…</Empty></div>

  const active = data.versions.find(v => v.is_active)

  return (
    <div>
      <PageTitle title="AI Model Management" subtitle={active ? `${active.architecture || 'CNN'} · trained on ${active.dataset_name || 'dataset'} · retraining is done offline (ml/training), not from this page` : 'Manage classification model versions'} />
      <Notice msg={notice.msg} />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <Kpi label="Active version" value={active?.version || '—'} icon={Cpu} />
        <Kpi label="Test accuracy (training run)" value={pct(active?.metadata?.test_accuracy ?? active?.evaluation?.test_accuracy ?? active?.accuracy)} icon={Target} tone="emerald" />
        <Kpi label="Classes" value={active?.metadata?.num_classes ?? data.loaded_classes.length} icon={Layers} tone="green" />
        <Kpi label="Dataset size" value={active?.dataset_size ?? '—'} icon={Database} tone="amber" />
      </div>

      <Panel title="How the AI decides" className="mb-6">
        <p className="text-sm text-slate-600">
          A result is shown to users only when the top prediction scores at least <b>{pct(data.thresholds.confidence)}</b> confidence
          and leads the runner-up category by at least <b>{pct(data.thresholds.margin)}</b> ({data.thresholds.source || 'calibrated'}; change in Settings). Otherwise users see "Not sure" and can correct it themselves.
        </p>
        <div className="flex flex-wrap gap-1.5 mt-3">
          {data.loaded_classes.map(c => <Tag key={c}>{c}</Tag>)}
        </div>
      </Panel>

      {active?.calibration && (
        <Panel title="Calibration" className="mb-6">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
            <div><p className="text-slate-400 text-xs">Confidence threshold</p><p className="font-semibold text-slate-800">{pct(active.calibration.confidence_threshold)}</p></div>
            <div><p className="text-slate-400 text-xs">Margin threshold</p><p className="font-semibold text-slate-800">{pct(active.calibration.margin_threshold)}</p></div>
            <div><p className="text-slate-400 text-xs">Coverage</p><p className="font-semibold text-slate-800">{pct(active.calibration.coverage)}</p></div>
            <div><p className="text-slate-400 text-xs">Accuracy when confident</p><p className="font-semibold text-slate-800">{pct(active.calibration.accuracy_when_confident)}</p></div>
          </div>
        </Panel>
      )}

      <EvaluationReport run={active?.latest_evaluation ?? null} />

      <Panel title="Versions">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="text-left text-slate-400 border-b border-slate-100">
              <th className="py-2 pr-3">Version</th><th className="pr-3">Accuracy</th><th className="pr-3">Classes</th><th className="pr-3">Dataset</th><th className="pr-3">Size</th><th className="pr-3">Created</th><th className="pr-3">Status</th><th />
            </tr></thead>
            <tbody>
              {data.versions.map(v => (
                <tr key={v.id} className="border-b border-slate-50">
                  <td className="py-2 pr-3 font-medium text-slate-800">{v.version}</td>
                  <td className="pr-3">{pct(v.metadata?.test_accuracy ?? v.evaluation?.test_accuracy ?? v.accuracy)}</td>
                  <td className="pr-3">{v.metadata?.num_classes ?? '—'}</td>
                  <td className="pr-3 max-w-[10rem] truncate" title={v.dataset_name}>{v.dataset_name || '—'}</td>
                  <td className="pr-3">{v.dataset_size ?? '—'}</td>
                  <td className="pr-3">{v.created_at ? new Date(v.created_at).toLocaleDateString() : '—'}</td>
                  <td className="pr-3">
                    {v.is_active ? <Tag tone="emerald">Active</Tag> : !v.file_exists ? <Tag tone="rose">File missing</Tag> : <Tag>Available</Tag>}
                  </td>
                  <td className="py-2">
                    {!v.is_active && v.file_exists && (
                      <Btn tone="primary" disabled={activating === v.id} onClick={() => activate(v)}><Rocket size={14} /> {activating === v.id ? 'Activating…' : 'Activate'}</Btn>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {data.versions.length === 0 && <Empty>No model versions found.</Empty>}
        </div>
      </Panel>
    </div>
  )
}

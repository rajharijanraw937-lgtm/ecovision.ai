import { Link } from 'react-router-dom'
import { Cpu, CheckCircle2, TrendingUp, TrendingDown } from 'lucide-react'
import { Card } from '../../dashboard/home/HomeCharts'

export interface ModelInfo {
  version: string; accuracy: number | null
  evaluation?: { test_accuracy?: number; test_size?: number } | null
  calibration?: { accuracy_when_confident?: number; coverage?: number } | null
}

/** Semicircle gauge drawn with SVG stroke-dasharray. */
function Gauge({ value }: { value: number }) {
  const len = Math.PI * 80
  return (
    <svg viewBox="0 0 200 115" className="w-48" aria-hidden>
      <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#e5e7eb" strokeWidth="18" strokeLinecap="round" />
      <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#16a34a" strokeWidth="18" strokeLinecap="round" strokeDasharray={`${len * value} ${len}`} />
    </svg>
  )
}

/** Numbers come from the model's own evaluation files (ml/evaluation/*), never invented. */
export default function ModelPerformance({ active, previous }: { active: ModelInfo | null; previous: ModelInfo | null }) {
  if (!active) return <Card icon={<Cpu className="text-green-700" size={24} />} title="AI Model Performance"><p className="text-sm text-gray-500">No active model.</p></Card>
  const acc = active.accuracy ?? active.evaluation?.test_accuracy ?? 0  // same figure as the KPI tile (recorded test accuracy)
  const rows = [
    ['With 3-view TTA (as served)', active.evaluation?.test_accuracy != null ? `${(active.evaluation.test_accuracy * 100).toFixed(1)}%` : '—'],
    ['Accurate when confident', active.calibration?.accuracy_when_confident != null ? `${(active.calibration.accuracy_when_confident * 100).toFixed(1)}%` : '—'],
    ['Answers (coverage)', active.calibration?.coverage != null ? `${(active.calibration.coverage * 100).toFixed(1)}%` : '—'],
  ]
  const delta = previous?.accuracy != null && active.accuracy != null ? (active.accuracy - previous.accuracy) * 100 : null
  return (
    <Card icon={<Cpu className="text-green-700" size={24} />} title="AI Model Performance">
      <p className="text-sm text-gray-500 -mt-2 mb-2">Current model: <b>v{active.version}</b>{active.evaluation?.test_size ? ` · ${active.evaluation.test_size} held-out test images` : ''}</p>
      <div className="flex flex-col sm:flex-row items-center gap-4">
        <div className="relative"><Gauge value={acc} /><div className="absolute inset-x-0 bottom-1 text-center"><p className="text-2xl font-extrabold">{(acc * 100).toFixed(1)}%</p><p className="text-xs text-gray-500">Accuracy</p></div></div>
        <dl className="flex-1 w-full rounded-xl bg-gray-50 divide-y divide-gray-200 text-sm">
          {rows.map(([k, v]) => <div key={k} className="flex justify-between px-3 py-2"><dt>{k}</dt><dd className="font-bold">{v}</dd></div>)}
        </dl>
      </div>
      <div className="mt-3 rounded-xl bg-green-50 px-3 py-2 flex items-center gap-2 text-sm">
        <CheckCircle2 className="text-green-700 shrink-0" size={20} />
        <span>{delta == null ? 'No earlier version to compare with.' : <>Accuracy {delta >= 0 ? <TrendingUp size={14} className="inline text-green-700" /> : <TrendingDown size={14} className="inline text-red-600" />} <b>{delta >= 0 ? '+' : ''}{delta.toFixed(1)}%</b> vs v{previous!.version} (as recorded for each version)</>}</span>
        <Link to="/admin/model" className="ml-auto text-green-700 font-semibold whitespace-nowrap hover:underline">Details →</Link>
      </div>
    </Card>
  )
}

import { Panel, Empty } from '../ui'
import { EvaluationRun } from '../content/types'

const pct = (v: number | null | undefined) => (v == null ? '—' : `${(v * 100).toFixed(1)}%`)

/** Recorded evaluation of the active model: overall + per-class precision/recall/F1 and the confusion matrix (from ml/evaluation). */
export default function EvaluationReport({ run }: { run: EvaluationRun | null }) {
  if (!run || !run.report.per_class_metrics) {
    return <Panel title="Evaluation report" className="mb-6"><Empty>No full evaluation recorded for this version. Run: python -m ml.evaluation.calibrate --model &lt;model.h5&gt; --dataset &lt;dataset&gt;</Empty></Panel>
  }
  const { classes = [], confusion_matrix: cm = [], per_class_metrics: pcm, weighted_avg: w } = run.report
  const max = Math.max(1, ...cm.flatMap((r, i) => r.filter((_, j) => j !== i)))
  return (
    <Panel title="Evaluation report" className="mb-6">
      <p className="text-xs text-slate-500 mb-3">Evaluated {new Date(run.evaluated_at).toLocaleString()} on {run.test_size} held-out test images · {run.report.method}{run.report.batch_ms_per_image_cpu ? ` · ${run.report.batch_ms_per_image_cpu} ms/image on CPU (batched)` : ''}</p>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-5">
        {[['Accuracy', run.accuracy], ['Macro precision', run.macro_precision], ['Macro recall', run.macro_recall], ['Macro F1-score', run.macro_f1]].map(([k, v]) => (
          <div key={k as string} className="rounded-xl bg-green-50 p-3"><p className="text-xs text-slate-500">{k}</p><p className="text-xl font-bold text-slate-900">{pct(v as number | null)}</p></div>
        ))}
      </div>
      <div className="grid xl:grid-cols-2 gap-6">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="text-left text-xs text-slate-500 border-b"><th className="py-1.5">Class</th><th>Precision</th><th>Recall</th><th>F1</th><th className="text-right">Test images</th></tr></thead>
            <tbody>{classes.map(c => { const m = pcm[c]; return (
              <tr key={c} className="border-b border-slate-50"><td className="py-1.5 capitalize">{c.replace('_', ' ')}</td><td>{pct(m.precision)}</td><td>{pct(m.recall)}</td>
                <td><span className={m.f1 < 0.85 ? 'text-amber-700 font-semibold' : ''}>{pct(m.f1)}</span></td><td className="text-right">{m.support}</td></tr>) })}</tbody>
            {w && <tfoot><tr className="font-semibold"><td className="py-1.5">Weighted avg</td><td>{pct(w.precision)}</td><td>{pct(w.recall)}</td><td>{pct(w.f1)}</td><td className="text-right">{run.test_size}</td></tr></tfoot>}
          </table>
          <p className="text-xs text-slate-500 mt-2">Precision: when the AI says X, how often it is X. Recall: of all real X, how many it found. Amber = F1 below 85%.</p>
        </div>
        <div className="overflow-x-auto">
          <p className="text-xs text-slate-500 mb-1">Confusion matrix — rows: actual class, columns: predicted class</p>
          <table className="text-[11px] border-collapse">
            <thead><tr><th />{classes.map(c => <th key={c} className="px-1 font-medium text-slate-500 [writing-mode:vertical-rl] rotate-180 h-20 capitalize">{c}</th>)}</tr></thead>
            <tbody>{cm.map((row, i) => (
              <tr key={classes[i]}><th className="pr-2 text-right font-medium text-slate-600 capitalize whitespace-nowrap">{classes[i]}</th>
                {row.map((v, j) => {
                  const bg = i === j ? `rgba(22,163,74,${0.25 + 0.6 * (v / Math.max(1, ...row))})` : v ? `rgba(239,68,68,${0.15 + 0.7 * (v / max)})` : 'transparent'
                  return <td key={j} title={`${classes[i]} → ${classes[j]}: ${v}`} className="w-8 h-7 text-center border border-white" style={{ background: bg }}>{v || ''}</td>
                })}</tr>))}</tbody>
          </table>
        </div>
      </div>
    </Panel>
  )
}

import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { SlidersHorizontal, RotateCcw, Save } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Panel, Btn, Tag, field, Notice, useNotice, errText } from '../../components/admin/ui'

interface Spec { value: number | null; type: string; min: number; max: number; description: string }
interface Data {
  settings: Record<string, Spec>
  effective: { confidence_threshold: number; margin_threshold: number; source: string; upload_max_mb: number }
  calibrated: { confidence_threshold: number; margin_threshold: number; note: string }
}
const LABELS: Record<string, string> = { 'ai.confidence_threshold': 'AI confidence threshold', 'ai.margin_threshold': 'AI margin threshold', 'uploads.max_mb': 'Maximum upload size (MB)' }

export default function AdminSettings() {
  const [d, setD] = useState<Data | null>(null)
  const [form, setForm] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  const n = useNotice()
  const apply = (x: Data) => { setD(x); setForm(Object.fromEntries(Object.entries(x.settings).map(([k, s]) => [k, s.value == null ? '' : String(s.value)]))) }
  useEffect(() => { api.get('/admin/settings').then(r => apply(r.data.data)).catch(e => n.fail(errText(e, 'Could not load settings.'))) }, [])

  const save = async (body: Record<string, string | null>, msg: string) => {
    setBusy(true)
    try { apply((await api.put('/admin/settings', body)).data.data); n.ok(msg) } catch (e) { n.fail(errText(e, 'Could not save.')) } finally { setBusy(false) }
  }
  if (!d) return <div><PageTitle title="Settings" /><Notice msg={n.msg} /><p className="text-slate-500">Loading…</p></div>

  return (
    <div>
      <PageTitle title="Settings" subtitle="Runtime configuration — changes apply to the next prediction, no restart needed" />
      <Notice msg={n.msg} />
      <div className="grid lg:grid-cols-2 gap-6">
        <Panel title={<span className="flex items-center gap-2"><SlidersHorizontal size={18} />AI decision thresholds</span>}>
          <p className="text-sm text-slate-600 mb-3">The AI only gives an answer when the top class score and the gap to the runner-up are both above these values; otherwise it says “Not sure” and asks the user.</p>
          <div className="rounded-xl bg-green-50 p-3 text-sm mb-4">
            In use now: confidence <b>{d.effective.confidence_threshold}</b>, margin <b>{d.effective.margin_threshold}</b> <Tag tone={d.effective.source === 'calibrated' ? 'emerald' : 'amber'}>{d.effective.source}</Tag>
            <p className="text-xs text-slate-600 mt-1">Calibrated defaults: {d.calibrated.confidence_threshold} / {d.calibrated.margin_threshold}. {d.calibrated.note} <Link to="/admin/model" className="text-green-700 underline">Model page</Link></p>
          </div>
          {['ai.confidence_threshold', 'ai.margin_threshold'].map(k => <Field key={k} k={k} spec={d.settings[k]} value={form[k]} onChange={v => setForm({ ...form, [k]: v })} placeholder="calibrated default" />)}
          <div className="flex gap-2 mt-4">
            <Btn disabled={busy} onClick={() => save({ 'ai.confidence_threshold': form['ai.confidence_threshold'], 'ai.margin_threshold': form['ai.margin_threshold'] }, 'Thresholds saved.')}><Save size={15} /> Save thresholds</Btn>
            <Btn tone="ghost" disabled={busy} onClick={() => save({ 'ai.confidence_threshold': null, 'ai.margin_threshold': null }, 'Reset to calibrated thresholds.')}><RotateCcw size={15} /> Reset to calibrated</Btn>
          </div>
          <p className="text-xs text-amber-700 mt-3">Lower values make the AI answer more often but be wrong more often. Values are score cut-offs, not guaranteed probabilities.</p>
        </Panel>
        <Panel title="Uploads">
          <Field k="uploads.max_mb" spec={d.settings['uploads.max_mb']} value={form['uploads.max_mb']} onChange={v => setForm({ ...form, 'uploads.max_mb': v })} placeholder="16 (server maximum)" />
          <p className="text-xs text-slate-500 mt-2">In use: {d.effective.upload_max_mb} MB. Every upload is also checked to really be a JPG/PNG/WebP image (not just by extension) and at least 32 px per side.</p>
          <Btn className="mt-3" disabled={busy} onClick={() => save({ 'uploads.max_mb': form['uploads.max_mb'] }, 'Upload limit saved.')}><Save size={15} /> Save</Btn>
          <div className="mt-6 border-t border-slate-100 pt-4 text-sm text-slate-600">
            <p className="font-semibold text-slate-800 mb-1">Configured outside the app (backend .env)</p>
            <p>Database URL, JWT secret, Google Places API key, VAPID push keys. They are secrets, so they are never shown or edited in the browser.</p>
          </div>
        </Panel>
      </div>
    </div>
  )
}

function Field({ k, spec, value, onChange, placeholder }: { k: string; spec: Spec; value: string; onChange: (v: string) => void; placeholder: string }) {
  return (
    <label className="block mb-3 text-sm font-medium text-slate-700">{LABELS[k]}
      <input type="number" step={spec.type === 'int' ? 1 : 0.01} min={spec.min} max={spec.max} value={value ?? ''} onChange={e => onChange(e.target.value)} placeholder={placeholder} className={`${field} mt-1`} />
      <span className="block text-xs font-normal text-slate-500 mt-0.5">{spec.description} · allowed {spec.min}–{spec.max}; leave empty for the default</span>
    </label>
  )
}

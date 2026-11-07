import { useEffect, useState } from 'react'
import { Download } from 'lucide-react'
import api from '../../services/api'
import { METHODS, errText, thisMonth } from './options'

interface Report {
  analyzed: { total: number; confident: number; by_category: Record<string, number> }
  recycled: { entries: number; total_kg: number; by_material: { material: string; kg: number; items: number | null }[]; by_method: Record<string, number> }
  goals: { id: number; material: string | null; target_kg: number; done_kg: number; percent: number }[]
  impact: { co2e_kg: number; basis_kg: number; source: string }
}
const Stat = ({ v, l }: { v: string | number; l: string }) => <div className="rounded-xl bg-green-50 p-3"><p className="text-xl font-extrabold">{v}</p><p className="text-xs text-gray-600">{l}</p></div>

export default function ReportPanel() {
  const [month, setMonth] = useState(thisMonth())
  const [r, setR] = useState<Report | null>(null)
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => { setR(null); setErr(''); api.get('/my-report', { params: { month } }).then(x => setR(x.data.data)).catch(e => setErr(errText(e, 'Could not load the report.'))) }, [month])
  const download = async () => {
    setBusy(true)
    try {
      const x = await api.get('/my-report/pdf', { params: { month }, responseType: 'blob' })
      const a = document.createElement('a'); a.href = URL.createObjectURL(x.data); a.download = `ecovision_my_report_${month}.pdf`; a.click(); URL.revokeObjectURL(a.href)
    } catch (e) { setErr(errText(e, 'Download failed.')) } finally { setBusy(false) }
  }
  return (
    <div className="card space-y-4">
      <div className="flex flex-wrap items-end gap-3">
        <label className="block"><span className="label">Month</span><input type="month" value={month} onChange={e => e.target.value && setMonth(e.target.value)} className="input-field" /></label>
        <button onClick={download} disabled={busy} className="btn-primary"><Download size={16} />{busy ? 'Preparing…' : 'Download PDF report'}</button>
      </div>
      {err && <p className="text-sm text-red-600">{err}</p>}
      {!r ? !err && <p className="text-sm text-gray-500">Loading…</p> : <>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <Stat v={r.analyzed.total} l="Waste images analysed" /><Stat v={`${r.recycled.total_kg} kg`} l="Logged as recycled" />
          <Stat v={r.recycled.entries} l="Recycling entries" /><Stat v={r.impact.basis_kg ? `${r.impact.co2e_kg} kg` : '—'} l="CO₂e avoided (estimate)" />
        </div>
        <div className="grid md:grid-cols-2 gap-4 text-sm">
          <div><p className="font-semibold mb-1">Analysed by category</p>{Object.keys(r.analyzed.by_category).length ? Object.entries(r.analyzed.by_category).map(([c, n]) => <p key={c} className="capitalize">{c}: {n}</p>) : <p className="text-gray-500">No analyses this month.</p>}</div>
          <div><p className="font-semibold mb-1">Recycled by material</p>{r.recycled.by_material.length ? r.recycled.by_material.map(m => <p key={m.material} className="capitalize">{m.material}: {m.kg} kg{m.items ? ` (${m.items} items)` : ''}</p>) : <p className="text-gray-500">Nothing logged this month.</p>}
            {Object.entries(r.recycled.by_method).map(([k, n]) => <p key={k} className="text-gray-500">{METHODS[k] || k}: {n}</p>)}</div>
        </div>
        {r.goals.length > 0 && <p className="text-sm">Goals: {r.goals.map(g => `${g.material || 'all'} ${g.done_kg}/${g.target_kg} kg (${g.percent}%)`).join(' · ')}</p>}
        <p className="text-xs text-gray-400">{r.impact.basis_kg ? r.impact.source : 'Impact not available: no weights logged this month.'}</p>
      </>}
    </div>
  )
}

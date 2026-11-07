import { useEffect, useState } from 'react'
import { Download } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import { CategoryPie, DailyLine, SimpleBars } from '../components/analytics/AnalyticsCharts'
import { fmtMonth, fmtWeek } from '../components/dashboard/DashboardCharts'
import { downloadAuthFile } from '../utils/authFiles'

interface A {
  range: { from: string; to: string }; total: number; recyclable: number; non_recyclable: number; special: number
  recyclable_pct: number; non_recyclable_pct: number; special_pct: number; by_category: { category: string; count: number }[]
  daily: { date: string; count: number }[]; weekly: { week: string; total: number; recyclable: number }[]
  monthly: { month: string; total: number; recyclable: number }[]; by_weekday: { day: string; count: number }[]; impact: { co2e_kg: number; total_kg: number }
}
const iso = (d: Date) => d.toISOString().slice(0, 10)
const ago = (n: number) => { const d = new Date(); d.setDate(d.getDate() - n); return iso(d) }
const PRESETS: [string, number][] = [['Today', 0], ['7 days', 6], ['30 days', 29], ['90 days', 89]]

export default function Analytics() {
  const [range, setRange] = useState({ from: ago(29), to: iso(new Date()) })
  const [d, setD] = useState<A | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!range.from || !range.to) return
    setLoading(true); setError('')
    api.get(`/insights/analytics?from=${range.from}&to=${range.to}`).then(r => setD(r.data.data))
      .catch(e => setError(e?.response?.data?.message || 'Could not load analytics.')).finally(() => setLoading(false))
  }, [range])

  const exportFile = (kind: 'csv' | 'pdf') => downloadAuthFile(`/reports/${kind}?from=${range.from}&to=${range.to}`, `ecovision_${range.from}_${range.to}.${kind}`).catch(() => setError(`Could not export ${kind.toUpperCase()}.`))

  return (
    <div className="space-y-6">
      <PageHeader title="Analytics" subtitle="Your detection statistics and recycling trends"
        action={<div className="flex gap-2"><button onClick={() => exportFile('csv')} className="btn-secondary text-sm py-1.5"><Download size={14} />CSV</button><button onClick={() => exportFile('pdf')} className="btn-secondary text-sm py-1.5"><Download size={14} />PDF</button></div>} />
      <div className="card flex flex-wrap items-center gap-2">
        {PRESETS.map(([label, n]) => <button key={label} onClick={() => setRange({ from: ago(n), to: iso(new Date()) })} className={`px-3 py-1.5 rounded-full text-xs font-medium ${range.from === ago(n) && range.to === iso(new Date()) ? 'bg-green-700 text-white' : 'bg-gray-100 text-gray-700'}`}>{label}</button>)}
        <span className="text-xs text-gray-500 ml-2">Custom:</span>
        <input type="date" value={range.from} max={range.to} onChange={e => setRange({ ...range, from: e.target.value })} className="input-field w-40 py-1.5" />
        <input type="date" value={range.to} min={range.from} onChange={e => setRange({ ...range, to: e.target.value })} className="input-field w-40 py-1.5" />
      </div>
      {error && <div className="bg-red-50 text-red-700 rounded-lg p-3 text-sm">{error}</div>}
      {loading || !d ? <div className="flex justify-center py-12"><LoadingSpinner size="lg" /></div> : <>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          {([['Analyses', d.total], ['Recyclable', `${d.recyclable_pct}%`], ['Not recyclable', `${d.non_recyclable_pct}%`], ['Special (e-waste)', `${d.special_pct}%`], ['Est. CO2e avoided', `${d.impact.co2e_kg} kg`]] as [string, string | number][])
            .map(([l, v]) => <div key={l} className="card"><p className="text-xs text-gray-500">{l}</p><p className="text-2xl font-bold text-gray-900">{v}</p></div>)}
        </div>
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card"><h3 className="font-semibold mb-2">Waste category distribution</h3><CategoryPie data={d.by_category} /></div>
          <div className="card"><h3 className="font-semibold mb-2">Daily analyses</h3><DailyLine data={d.daily} /></div>
          <div className="card"><h3 className="font-semibold mb-2">Recyclable vs non-recyclable</h3>
            <SimpleBars data={[{ name: 'Recyclable', count: d.recyclable }, { name: 'Not recyclable', count: d.non_recyclable }, { name: 'Special', count: d.special }]} x="name" bars={[{ key: 'count', name: 'Items', color: '#15803d' }]} /></div>
          <div className="card"><h3 className="font-semibold mb-2">Category comparison</h3><SimpleBars data={d.by_category} x="category" bars={[{ key: 'count', name: 'Items', color: '#16a34a' }]} /></div>
          <div className="card"><h3 className="font-semibold mb-2">Weekly recycling (last 8 weeks)</h3>
            <SimpleBars data={d.weekly.map(w => ({ ...w, week: fmtWeek(w.week) }))} x="week" bars={[{ key: 'total', name: 'All', color: '#86efac' }, { key: 'recyclable', name: 'Recyclable', color: '#15803d' }]} /></div>
          <div className="card"><h3 className="font-semibold mb-2">Monthly trend (last 12 months)</h3>
            <SimpleBars data={d.monthly.map(m => ({ ...m, month: fmtMonth(m.month) }))} x="month" bars={[{ key: 'total', name: 'All', color: '#86efac' }, { key: 'recyclable', name: 'Recyclable', color: '#15803d' }]} /></div>
          <div className="card lg:col-span-2"><h3 className="font-semibold mb-2">Your activity by weekday</h3><SimpleBars data={d.by_weekday} x="day" bars={[{ key: 'count', name: 'Analyses', color: '#0ea5e9' }]} /></div>
        </div>
      </>}
    </div>
  )
}

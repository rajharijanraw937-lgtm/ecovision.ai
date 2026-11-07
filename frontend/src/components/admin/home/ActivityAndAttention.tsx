import { useNavigate } from 'react-router-dom'
import { AreaChart, Area, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { BarChart3, AlertCircle, MessageSquare, MapPin, ShieldAlert, Settings, ChevronRight } from 'lucide-react'
import { Card } from '../../dashboard/home/HomeCharts'

type Day = { date: string; count: number }
const fmt = (d: string) => new Date(d + 'T00:00:00').toLocaleDateString(undefined, { month: 'short', day: 'numeric' })

export function PredictionActivity({ total, uncertain }: { total: Day[]; uncertain: Day[] }) {
  const data = total.map((d, i) => ({ date: d.date, total: d.count, uncertain: uncertain[i]?.count ?? 0 }))
  return (
    <Card icon={<BarChart3 className="text-green-700" size={24} />} title="Prediction Activity" right={<span className="text-xs text-gray-500">last 30 days</span>}>
      {!data.some(d => d.total) ? <p className="text-sm text-gray-400 py-10 text-center">No predictions in the last 30 days.</p> : (
        <ResponsiveContainer width="100%" height={210}>
          <AreaChart data={data}>
            <defs><linearGradient id="gTot" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#16a34a" stopOpacity={0.35} /><stop offset="100%" stopColor="#16a34a" stopOpacity={0} /></linearGradient></defs>
            <XAxis dataKey="date" tickFormatter={fmt} tick={{ fontSize: 11 }} minTickGap={24} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} width={28} />
            <Tooltip labelFormatter={v => fmt(String(v))} /><Legend iconSize={10} wrapperStyle={{ fontSize: 12 }} verticalAlign="top" />
            <Area type="monotone" dataKey="total" name="Total predictions" stroke="#15803d" strokeWidth={2.5} fill="url(#gTot)" />
            <Area type="monotone" dataKey="uncertain" name="Uncertain predictions" stroke="#86efac" strokeWidth={2} fill="#dcfce7" fillOpacity={0.5} />
          </AreaChart>
        </ResponsiveContainer>)}
    </Card>
  )
}

interface Queues { pending_places: number; open_reports: number; new_corrections: number }

export function NeedsAttention({ q, placesConfigured }: { q: Queues; placesConfigured: boolean }) {
  const navigate = useNavigate()
  const rows = [
    { icon: MessageSquare, label: 'Review user corrections', sub: `${q.new_corrections} pending`, n: q.new_corrections, to: '/admin/feedback' },
    { icon: MapPin, label: 'Recycling centre approvals', sub: `${q.pending_places} pending`, n: q.pending_places, to: '/admin/centres' },
    { icon: ShieldAlert, label: 'Community reports', sub: `${q.open_reports} open`, n: q.open_reports, to: '/admin/moderation' },
    { icon: Settings, label: 'Google Places integration', sub: placesConfigured ? 'Configured' : 'Not configured (optional)', n: 0, to: '', warn: !placesConfigured, hint: 'Set GOOGLE_PLACES_API_KEY in backend/.env to add Google Maps results' },
  ]
  const open = rows.reduce((s, r) => s + r.n, 0)
  return (
    <Card icon={<AlertCircle className="text-red-600" size={24} />} title="Needs Attention" right={<span className={`min-w-6 h-6 px-2 rounded-full text-xs font-bold flex items-center justify-center ${open ? 'bg-red-600 text-white' : 'bg-green-100 text-green-800'}`}>{open}</span>}>
      <div className="space-y-2">
        {rows.map(r => (
          <button key={r.label} onClick={() => r.to && navigate(r.to)} title={'hint' in r ? r.hint : undefined} disabled={!r.to} className="w-full flex items-center gap-3 rounded-xl border border-gray-100 px-3 py-2.5 text-left enabled:hover:bg-green-50">
            <r.icon size={20} className={r.n ? 'text-red-600' : 'text-green-700'} />
            <span className="min-w-0"><span className="block font-semibold text-sm text-gray-900">{r.label}</span>
              <span className={`text-xs ${r.warn ? 'inline-block rounded bg-red-50 text-red-700 px-1.5' : r.n ? 'text-red-600' : 'text-gray-500'}`}>{r.sub}</span></span>
            {r.to && <ChevronRight size={18} className="ml-auto text-gray-400" />}
          </button>
        ))}
      </div>
    </Card>
  )
}

import { Link, useNavigate } from 'react-router-dom'
import { Clock, ArrowRight, Image, UserPlus, LogIn, Settings2, MapPin, FileText, Activity, CheckCircle2, AlertCircle, Users, Download, Cpu, Megaphone } from 'lucide-react'
import { Card } from '../../dashboard/home/HomeCharts'
import { ActivityItem } from '../dashboard/sections'

const ACTION: Record<string, [string, typeof Image]> = {
  predict: ['Prediction made', Image], prediction: ['Prediction made', Image], register: ['New user registered', UserPlus], login: ['User signed in', LogIn],
}
const label = (a: string): [string, typeof Image] => ACTION[a] || (a.startsWith('admin_') ? [a.slice(6).replace(/_/g, ' '), Settings2] : a.includes('centre') ? [a.replace(/_/g, ' '), MapPin] : [a.replace(/_/g, ' '), FileText])

function ago(iso: string) {
  const m = Math.round((Date.now() - new Date(iso + (iso.endsWith('Z') ? '' : 'Z')).getTime()) / 60000)
  return m < 1 ? 'just now' : m < 60 ? `${m} min ago` : m < 1440 ? `${Math.round(m / 60)} h ago` : `${Math.round(m / 1440)} d ago`
}

export function RecentActivity({ items }: { items: ActivityItem[] }) {
  return (
    <Card icon={<Clock className="text-green-700" size={24} />} title="Recent Activity" right={<Link to="/admin/logs" className="text-sm text-green-700 font-semibold flex items-center gap-1 hover:underline">View all <ArrowRight size={14} /></Link>}>
      {!items.length ? <p className="text-sm text-gray-400 py-6 text-center">No recent activity.</p> : (
        <ul className="space-y-2.5">{items.slice(0, 5).map(a => { const [t, Icon] = label(a.action); return (
          <li key={a.id} className="flex items-start gap-3"><Icon size={20} className="text-green-700 mt-0.5 shrink-0" />
            <div className="min-w-0"><p className="text-sm font-semibold text-gray-900 capitalize truncate">{t}</p>
              <p className="text-xs text-gray-500">{a.user_id != null ? `User #${a.user_id}` : 'System'}{a.resource_type ? ` · ${a.resource_type}${a.resource_id != null ? ` #${a.resource_id}` : ''}` : ''}</p></div>
            <span className="ml-auto text-xs text-gray-500 whitespace-nowrap">{ago(a.created_at)}</span></li>) })}</ul>)}
    </Card>
  )
}

export function SystemHealth({ modelOk, placesOk, pushDevices, errors7d }: { modelOk: boolean; placesOk: boolean; pushDevices: number; errors7d: number }) {
  const rows: [string, boolean, string][] = [
    ['AI inference model', modelOk, modelOk ? 'Online' : 'Not loaded'],
    ['Database', true, 'Online'],
    ['Google Places API', placesOk, placesOk ? 'Configured' : 'Not configured'],
    ['Push notifications', true, `${pushDevices} device${pushDevices === 1 ? '' : 's'}`],
    ['Errors (7 days)', errors7d === 0, errors7d === 0 ? 'None' : `${errors7d}`],
  ]
  const allOk = modelOk && errors7d === 0
  return (
    <Card icon={<Activity className="text-green-700" size={24} />} title="System Health" right={<span className={`text-xs font-semibold rounded-lg px-2 py-1 ${allOk ? 'bg-green-100 text-green-800' : 'bg-amber-100 text-amber-800'}`}>{allOk ? 'Core systems OK' : 'Check items below'}</span>}>
      <ul className="space-y-2">{rows.map(([k, ok, v]) => (
        <li key={k} className="flex items-center gap-2 text-sm">{ok ? <CheckCircle2 size={18} className="text-green-600" /> : <AlertCircle size={18} className="text-amber-500" />}<span className="font-medium">{k}</span>
          <span className={`ml-auto text-xs font-semibold rounded-md px-2 py-0.5 ${ok ? 'bg-green-50 text-green-700' : 'bg-amber-50 text-amber-700'}`}>{v}</span></li>))}</ul>
      <p className="text-[11px] text-gray-400 mt-2">“Database: Online” means this page’s data just loaded from it.</p>
    </Card>
  )
}

export function AdminActions({ onExport, exporting }: { onExport: () => void; exporting: boolean }) {
  const navigate = useNavigate()
  const items = [
    { label: 'Manage Users', icon: Users, run: () => navigate('/admin/users') },
    { label: 'Add Recycling Centre', icon: MapPin, run: () => navigate('/admin/centres?add=1') },
    { label: exporting ? 'Exporting…' : 'Export Report (CSV)', icon: Download, run: onExport },
    { label: 'Model & Versions', icon: Cpu, run: () => navigate('/admin/model') },
    { label: 'Broadcast', icon: Megaphone, run: () => navigate('/admin/broadcast') },
  ]
  return (
    <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
      {items.map(({ label: l, icon: Icon, run }, i) => (
        <button key={i} onClick={run} disabled={exporting && i === 2}
          className={`rounded-2xl px-4 py-4 flex items-center justify-center gap-2.5 font-semibold shadow-sm transition hover:-translate-y-0.5 hover:shadow-md ${i === 0 ? 'bg-gradient-to-r from-green-700 to-green-500 text-white' : 'bg-white border border-gray-100 text-gray-900'}`}>
          <Icon size={20} className={i === 0 ? '' : 'text-green-700'} />{l}
        </button>
      ))}
    </div>
  )
}

import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ScanLine, Recycle, Scale, ChevronRight, BarChart3 } from 'lucide-react'
import api from '../../services/api'

/** Keeps three different facts apart: what the AI saw, what could be recycled, and what the user actually logged as recycled. */
export default function ImpactFunnel({ loggedKg, loggedEntries }: { loggedKg: number; loggedEntries: number }) {
  const [d, setD] = useState<{ total: number; recyclable: number } | null>(null)
  useEffect(() => { api.get('/insights/dashboard').then(r => setD(r.data.data)).catch(() => setD(null)) }, [])
  const steps = [
    { icon: ScanLine, title: '1 · Detected by AI', value: d ? `${d.total} items` : '—', note: 'every image you analysed' },
    { icon: Recycle, title: '2 · Potentially recyclable', value: d ? `${d.recyclable} items` : '—', note: 'AI was confident and the material is usually recyclable — not proof it was recycled' },
    { icon: Scale, title: '3 · Logged as recycled', value: `${loggedKg} kg`, note: `${loggedEntries} weight entr${loggedEntries === 1 ? 'y' : 'ies'} you recorded — the only basis for CO₂e estimates` },
  ]
  return (
    <div className="card">
      <div className="flex items-center mb-3"><h3 className="font-semibold text-gray-900">From detection to real recycling</h3>
        <Link to="/dashboard/analytics" className="ml-auto text-sm text-green-700 font-semibold flex items-center gap-1 hover:underline"><BarChart3 size={15} />Detailed analytics</Link></div>
      <div className="grid md:grid-cols-3 gap-3">
        {steps.map((s, i) => (
          <div key={s.title} className="relative rounded-xl bg-green-50/70 p-4">
            <s.icon className="text-green-700" size={22} />
            <p className="text-xs font-semibold text-green-900 mt-2 uppercase tracking-wide">{s.title}</p>
            <p className="text-2xl font-extrabold text-gray-900">{s.value}</p>
            <p className="text-xs text-gray-600 mt-1">{s.note}</p>
            {i < 2 && <ChevronRight className="hidden md:block absolute -right-4 top-1/2 -translate-y-1/2 text-green-300 z-10" size={28} />}
          </div>
        ))}
      </div>
    </div>
  )
}

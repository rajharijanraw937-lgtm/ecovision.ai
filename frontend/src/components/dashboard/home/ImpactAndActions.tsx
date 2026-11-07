import { useNavigate, Link } from 'react-router-dom'
import { Leaf, TreeDeciduous, Droplet, ScanLine, Camera, Recycle, MapPin, ArrowRight, Trophy, Users, BookOpen, AlertTriangle } from 'lucide-react'
import { Card } from './HomeCharts'

/** Only sourced numbers: CO2e from EPA WARM; water shown only when a verified factor exists (none today). */
export function ImpactCard({ co2e, water }: { co2e: number; water: number | null }) {
  return (
    <Card icon={<Leaf className="text-green-700" size={24} />} title="Environmental Impact">
      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-xl bg-green-50 p-3">
          <TreeDeciduous className="text-green-700" size={22} />
          <p className="text-xl font-extrabold mt-1">{co2e} kg</p>
          <p className="text-sm text-gray-700">CO₂e Avoided</p>
          <p className="text-xs text-gray-500 mt-1">≈ US EPA WARM v16 estimate</p>
        </div>
        <div className="rounded-xl bg-sky-50 p-3">
          <Droplet className="text-sky-600" size={22} />
          <p className="text-xl font-extrabold mt-1">{water != null ? `${water} L` : '—'}</p>
          <p className="text-sm text-gray-700">Water Saved</p>
          <p className="text-xs text-gray-500 mt-1">{water != null ? '≈ water conserved by recycling' : 'Not available: no verified water factor yet'}</p>
        </div>
      </div>
      <Link to="/dashboard/environmental" className="text-sm text-green-700 font-semibold hover:underline inline-block mt-3">Log weights & methodology →</Link>
    </Card>
  )
}

const ACTIONS = [
  { label: 'Analyze Waste', icon: ScanLine, path: '/dashboard/detect' },
  { label: 'Live Camera', icon: Camera, path: '/dashboard/camera' },
  { label: 'Recycling Guide', icon: Recycle, path: '/dashboard/recycling' },
  { label: 'Find Centres', icon: MapPin, path: '/dashboard/centres' },
]

export function ActionRow() {
  const navigate = useNavigate()
  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
      {ACTIONS.map(({ label, icon: Icon, path }, i) => (
        <button key={path} onClick={() => navigate(path)}
          className={`rounded-2xl px-5 py-4 flex items-center gap-3 text-left font-semibold shadow-sm transition hover:-translate-y-0.5 hover:shadow-md ${i === 0 ? 'bg-gradient-to-r from-green-700 to-green-500 text-white' : 'bg-white border border-gray-100 text-gray-900'}`}>
          <Icon size={24} className={i === 0 ? '' : 'text-green-700'} /><span className="text-base">{label}</span><ArrowRight size={18} className="ml-auto" />
        </button>
      ))}
    </div>
  )
}

const EXPLORE = [
  { label: 'Rewards', icon: Trophy, path: '/dashboard/rewards' },
  { label: 'Community', icon: Users, path: '/dashboard/community' },
  { label: 'Education', icon: BookOpen, path: '/dashboard/education' },
  { label: 'Common Mistakes', icon: AlertTriangle, path: '/dashboard/mistakes' },
]

/** Extra user features kept out of the sidebar (which lists only the core user modules). */
export function ExploreRow() {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex flex-wrap items-center gap-2">
      <span className="text-sm font-semibold text-gray-700 mr-2">Explore more</span>
      {EXPLORE.map(({ label, icon: Icon, path }) => (
        <Link key={path} to={path} className="inline-flex items-center gap-1.5 rounded-full bg-green-50 text-green-800 px-3 py-1.5 text-sm font-medium hover:bg-green-100"><Icon size={15} />{label}</Link>
      ))}
    </div>
  )
}

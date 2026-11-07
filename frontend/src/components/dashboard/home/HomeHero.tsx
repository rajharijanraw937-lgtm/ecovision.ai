import { Link } from 'react-router-dom'
import { Recycle, TreePine, Trees, Wind } from 'lucide-react'

/** Page title with a small drawn eco scene (icons + gradient hills, no external images). */
export default function HomeHero({ name }: { name: string }) {
  const initials = name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase() || 'EV'
  return (
    <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-white via-white to-green-50 border border-green-100 px-6 py-5 flex items-center gap-4">
      <div className="relative z-10 min-w-0">
        <h1 className="text-2xl md:text-3xl font-extrabold text-green-950 tracking-tight">
          EcoVision AI <span className="font-semibold text-lg md:text-2xl text-green-900">— Smart Waste Management Dashboard</span>
        </h1>
        <p className="text-gray-500 mt-1">Classify • Recycle • Reduce • Create Impact</p>
        <p className="text-sm text-green-800 mt-1">Welcome back, {name.split(' ')[0]}</p>
      </div>
      <div aria-hidden className="hidden lg:block absolute right-24 bottom-0 w-80 h-full pointer-events-none">
        <div className="absolute bottom-0 left-0 right-0 h-10 rounded-t-[100%] bg-gradient-to-t from-green-300 to-green-200" />
        <TreePine className="absolute bottom-6 left-6 text-green-600" size={34} />
        <Trees className="absolute bottom-6 left-20 text-green-500" size={30} />
        <Wind className="absolute top-3 right-12 text-green-300" size={30} />
        <div className="absolute bottom-6 left-1/2 -translate-x-1/2 bg-green-600 rounded-xl p-2 shadow-lg"><Recycle className="text-white" size={30} /></div>
        <TreePine className="absolute bottom-6 right-8 text-green-600" size={28} />
      </div>
      <Link to="/dashboard/profile" aria-label="Your profile" className="relative z-10 ml-auto shrink-0 w-11 h-11 rounded-full bg-green-800 text-white font-bold flex items-center justify-center">{initials}</Link>
    </div>
  )
}

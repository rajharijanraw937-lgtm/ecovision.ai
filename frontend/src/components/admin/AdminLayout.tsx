import { useEffect, useState } from 'react'
import { Outlet, NavLink, useNavigate, useLocation } from 'react-router-dom'
import { BarChart3, HeartPulse, Settings, Bell, LayoutDashboard, Users, Tags, MapPin, ScanSearch, MessageSquare, Cpu, LogOut, Menu, Leaf, Search } from 'lucide-react'
import { useAuth } from '../../context/AuthContext'
import api from '../../services/api'
import { useEscape } from './ui'

const GROUPS = [
  { title: 'Main', items: [
    { to: '/admin/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/admin/users', label: 'User Management', icon: Users },
    { to: '/admin/predictions', label: 'AI Predictions', icon: ScanSearch },
    { to: '/admin/model', label: 'AI Model Management', icon: Cpu },
    { to: '/admin/categories', label: 'Waste Categories', icon: Tags },
    { to: '/admin/centres', label: 'Recycling Centre Management', icon: MapPin, queue: 'pending_places' },
    { to: '/admin/feedback', label: 'User Corrections', icon: MessageSquare, queue: 'new_corrections' },
    { to: '/admin/analytics', label: 'Analytics & Reports', icon: BarChart3 },
    { to: '/admin/health', label: 'System Health', icon: HeartPulse },
    { to: '/admin/settings', label: 'Settings', icon: Settings },
  ] },
]

export default function AdminLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [open, setOpen] = useState(false)
  const [queues, setQueues] = useState<Record<string, number>>({})

  useEffect(() => { setOpen(false); api.get('/admin/overview').then(r => setQueues(r.data.data.queues)).catch(() => {}) }, [location.pathname])
  useEscape(() => setOpen(false))

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {open && <div className="fixed inset-0 bg-black/50 z-30 lg:hidden" onClick={() => setOpen(false)} />}
      <aside className={`w-72 bg-gradient-to-b from-[#0b3d1f] via-[#0f4a26] to-[#0b3d1f] text-white flex flex-col fixed lg:static inset-y-0 left-0 z-40 transform transition-transform ${open ? 'translate-x-0' : '-translate-x-full'} lg:translate-x-0`}>
        <div className="px-5 pt-5 pb-4 flex items-center gap-3">
          <Leaf className="text-green-400 fill-green-500/30 shrink-0" size={34} />
          <div><p className="font-bold text-xl leading-tight">EcoVision AI</p><p className="text-xs uppercase tracking-[0.2em] text-green-100/80">Admin Console</p></div>
        </div>
        <nav className="flex-1 overflow-y-auto px-3 pb-3 [scrollbar-width:thin] [scrollbar-color:rgba(255,255,255,.2)_transparent]">
          {GROUPS.map((g, gi) => (
            <div key={g.title} className={gi ? 'mt-2 pt-2 border-t border-white/10' : ''}>
              {gi > 0 && <p className="px-3.5 pb-1 text-[10px] uppercase tracking-widest text-green-200/60">{g.title}</p>}
              {g.items.map(({ to, label, icon: Icon, end, queue }: { to: string; label: string; icon: typeof Users; end?: boolean; queue?: string }) => (
                <NavLink key={to} to={to} end={end} className={({ isActive }) => `flex items-center gap-3.5 px-3.5 py-2.5 rounded-xl text-[15px] font-medium transition ${isActive ? 'bg-gradient-to-r from-green-500 to-green-600 text-white shadow-md shadow-green-950/30' : 'text-green-50/90 hover:bg-white/10'}`}>
                  <Icon size={20} /><span className="flex-1">{label}</span>
                  {queue && queues[queue] > 0 && <span className="min-w-[22px] h-[22px] text-center text-xs font-bold rounded-full bg-green-400 text-green-950 px-1.5 leading-[22px]">{queues[queue]}</span>}
                </NavLink>
              ))}
            </div>
          ))}
          <button onClick={() => { logout(); navigate('/login') }} className="mt-2 pt-3 border-t border-white/10 w-full flex items-center gap-3.5 px-3.5 py-2.5 rounded-xl text-[15px] text-green-50/90 hover:bg-red-600/80"><LogOut size={20} />Logout</button>
        </nav>
      </aside>
      <main className="flex-1 overflow-y-auto bg-gray-50">
        <header className="sticky top-0 z-20 bg-white/90 backdrop-blur border-b border-gray-100 px-4 lg:px-8 py-2.5 flex items-center gap-3">
          <button className="lg:hidden p-2 rounded-lg hover:bg-gray-100" onClick={() => setOpen(true)} aria-label="Open admin menu"><Menu size={20} /></button>
          <p className="hidden md:block text-sm text-gray-600">Signed in as <span className="font-semibold text-gray-900">{user?.profile?.full_name || user?.email}</span> · <span className="ml-1 rounded-lg bg-green-100 text-green-800 font-semibold px-2 py-0.5">Administrator</span></p>
          <form onSubmit={e => { e.preventDefault(); const q = new FormData(e.currentTarget).get('q'); navigate(`/admin/users?q=${encodeURIComponent(String(q || ''))}`) }} className="ml-auto relative w-full max-w-sm">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input name="q" aria-label="Search users" placeholder="Search users by name, email, city…" className="w-full rounded-xl border border-gray-200 bg-white pl-9 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-500" />
          </form>
          <button onClick={() => navigate('/admin/notifications')} aria-label={`Admin notifications (${queues.admin_unread || 0} unread)`} className="relative p-2 rounded-xl border border-gray-200 bg-white hover:bg-green-50">
            <Bell size={18} />{queues.admin_unread > 0 && <span className="absolute -top-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-red-500" />}
          </button>
          <span className="w-10 h-10 shrink-0 rounded-full bg-green-800 text-white font-bold flex items-center justify-center" title={user?.email}>{(user?.profile?.full_name || 'EV').split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()}</span>
        </header>
        <div className="admin-theme p-4 lg:p-8 max-w-[1500px] mx-auto"><Outlet /></div>
      </main>
    </div>
  )
}

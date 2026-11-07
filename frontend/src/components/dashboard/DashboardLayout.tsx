import { useState, useEffect } from 'react'
import { Outlet, NavLink, useNavigate, useLocation } from 'react-router-dom'
import NotificationBell from '../shared/NotificationBell'
import { useAuth } from '../../context/AuthContext'
import { Leaf, Home, Camera, Recycle, MapPin, History, UserCog, LogOut, ChevronLeft, ChevronRight, Scan, Menu, ClipboardCheck, Sparkles } from 'lucide-react'

const groups = [[  // exactly the user features; admin pages are never linked from the user app
  { to: '/dashboard', label: 'Dashboard', icon: Home, end: true },
  { to: '/dashboard/detect', label: 'AI Waste Detection', icon: Scan },
  { to: '/dashboard/camera', label: 'Live Camera', icon: Camera },
  { to: '/dashboard/smart-recommendation', label: 'Smart Recommendation', icon: Sparkles },
  { to: '/dashboard/recycling', label: 'Recycling Guide', icon: Recycle },
  { to: '/dashboard/centres', label: 'Recycling Centres', icon: MapPin },
  { to: '/dashboard/environmental', label: 'My Impact', icon: Leaf },
  { to: '/dashboard/my-recycling', label: 'My Recycling', icon: ClipboardCheck },
  { to: '/dashboard/history', label: 'Prediction History', icon: History },
  { to: '/dashboard/profile', label: 'Profile & Settings', icon: UserCog },
]]
const link = (active: boolean) => `flex items-center gap-3.5 px-3.5 py-2.5 rounded-xl text-[15px] font-medium transition-all ${active ? 'bg-gradient-to-r from-green-500 to-green-600 text-white shadow-md shadow-green-950/30' : 'text-green-50/90 hover:bg-white/10'}`

export default function DashboardLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => setMobileOpen(false), [location.pathname])
  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') setMobileOpen(false) }
    window.addEventListener('keydown', esc)
    return () => window.removeEventListener('keydown', esc)
  }, [])

  const handleLogout = () => { logout(); navigate('/login') }

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {mobileOpen && <div className="fixed inset-0 bg-black/40 z-30 md:hidden" onClick={() => setMobileOpen(false)} />}
      <aside className={`${collapsed ? 'md:w-20' : 'md:w-72'} w-72 sidebar-transition bg-gradient-to-b from-[#0b3d1f] via-[#0f4a26] to-[#0b3d1f] text-white flex flex-col flex-shrink-0 fixed md:static inset-y-0 left-0 z-40 transform ${mobileOpen ? 'translate-x-0' : '-translate-x-full'} md:translate-x-0 transition-transform`}>
        <div className="flex items-center gap-3 px-5 pt-5 pb-4">
          <Leaf className="text-green-400 shrink-0 fill-green-500/30" size={34} />
          {!collapsed && <div className="min-w-0"><p className="font-bold text-xl leading-tight">EcoVision AI</p><p className="text-xs text-green-100/80">AI-Powered Waste Management</p></div>}
          <button onClick={() => setCollapsed(!collapsed)} aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'} className="hidden md:block p-1.5 rounded-lg hover:bg-white/10 ml-auto">
            {collapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
          </button>
        </div>
        <nav className="flex-1 px-3 pb-3 overflow-y-auto [scrollbar-width:thin] [scrollbar-color:rgba(255,255,255,.2)_transparent]">
          {groups.map((items, gi) => (
            <div key={gi} className={`space-y-1 ${gi ? 'mt-3 pt-3 border-t border-white/15' : ''}`}>
              {items.map(({ to, label, icon: Icon, end }) => (
                <NavLink key={to} to={to} end={end} title={collapsed ? label : undefined} className={({ isActive }) => link(isActive)}>
                  <Icon size={20} className="flex-shrink-0" />{!collapsed && <span>{label}</span>}
                </NavLink>
              ))}
            </div>
          ))}
        </nav>
        <div className="m-3 rounded-2xl bg-white/10 border border-white/10 p-3">
          <div className="flex items-center gap-3 p-1">
            <span className="w-10 h-10 rounded-full bg-green-600 flex items-center justify-center shrink-0"><Leaf size={20} /></span>
            {!collapsed && <span className="min-w-0"><span className="block font-semibold truncate">{user?.profile?.full_name || 'Signed in'}</span><span className="block text-xs text-green-100/80 truncate">{user?.email}</span></span>}
          </div>
          <button onClick={handleLogout} className="mt-2 flex items-center gap-3 px-2 py-2 rounded-xl hover:bg-red-600/80 w-full text-left text-green-50 text-sm">
            <LogOut size={18} className="flex-shrink-0" />{!collapsed && <span>Logout</span>}
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-y-auto">
        <header className="sticky top-0 z-20 bg-white/90 backdrop-blur border-b border-gray-100 px-4 md:px-6 py-2 flex items-center gap-3">
          <button onClick={() => setMobileOpen(true)} className="md:hidden p-2 rounded-lg hover:bg-gray-100" aria-label="Open menu"><Menu size={20} /></button>
          <span className="md:hidden font-bold text-green-800">EcoVision AI</span>
          <div className="ml-auto"><NotificationBell /></div>
        </header>
        <div className="p-4 md:p-6 max-w-7xl mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  )
}

import { useEffect, useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { Bell } from 'lucide-react'
import api from '../../services/api'

export default function NotificationBell() {
  const [count, setCount] = useState(0)
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => {
    const load = () => api.get('/notifications/unread-count').then(r => setCount(r.data.data?.unread_count || 0)).catch(() => {})
    load()
    const id = setInterval(load, 60000)
    window.addEventListener('notifications-changed', load)
    return () => { clearInterval(id); window.removeEventListener('notifications-changed', load) }
  }, [location.pathname])

  return (
    <button onClick={() => navigate('/dashboard/notifications')} className="relative p-2 rounded-lg hover:bg-gray-100" aria-label={`Notifications (${count} unread)`}>
      <Bell size={20} className="text-gray-600" />
      {count > 0 && (
        <span className="absolute -top-0.5 -right-0.5 min-w-[18px] h-[18px] px-1 rounded-full bg-red-500 text-white text-[10px] font-bold flex items-center justify-center">
          {count > 99 ? '99+' : count}
        </span>
      )}
    </button>
  )
}

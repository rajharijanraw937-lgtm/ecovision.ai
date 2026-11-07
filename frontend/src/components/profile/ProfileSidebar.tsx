import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Camera, Trophy, Bell, LogOut, Star, Flame, User as UserIcon } from 'lucide-react'
import api from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useAuthImage } from '../../utils/authFiles'
import DeleteAccount from './DeleteAccount'

interface Stats { detections: number; confident: number; categories: number; recycled_kg: number; member_since: string }
interface Rw { points: number; streak_days: number; badges: { code: string; name: string }[] }

export default function ProfileSidebar() {
  const { user, updateUser, logout } = useAuth()
  const navigate = useNavigate()
  const [stats, setStats] = useState<Stats | null>(null)
  const [rw, setRw] = useState<Rw | null>(null)
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)
  const [version, setVersion] = useState(0)
  const input = useRef<HTMLInputElement>(null)
  const avatarUrl = user?.profile?.avatar_url
  const avatar = useAuthImage(avatarUrl ? `${avatarUrl.replace(/^\/api/, '')}?v=${version}` : null)

  useEffect(() => {
    api.get('/insights/profile-stats').then(r => setStats(r.data.data)).catch(() => {})
    api.get('/rewards/summary').then(r => setRw(r.data.data)).catch(() => {})
  }, [])

  const upload = async (file: File) => {
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) { setMsg({ ok: false, t: 'Use a JPG, PNG or WEBP image.' }); return }
    if (file.size > 2 * 1024 * 1024) { setMsg({ ok: false, t: 'Image must be 2 MB or smaller.' }); return }
    const form = new FormData(); form.append('avatar', file)
    setBusy(true); setMsg(null)
    try { const r = await api.post('/auth/avatar', form, { headers: { 'Content-Type': 'multipart/form-data' } }); updateUser(r.data.data); setVersion(v => v + 1); setMsg({ ok: true, t: 'Profile picture updated.' }) }
    catch (e) { setMsg({ ok: false, t: (e as { response?: { data?: { message?: string } } })?.response?.data?.message || 'Upload failed.' }) } finally { setBusy(false) }
  }

  return (
    <div className="space-y-4">
      <div className="card text-center">
        <div className="relative w-28 h-28 mx-auto">
          <div className="w-28 h-28 rounded-full bg-green-100 overflow-hidden flex items-center justify-center">
            {avatar ? <img src={avatar} alt="Profile" className="w-full h-full object-cover" /> : <UserIcon size={48} className="text-green-700" />}
          </div>
          <button onClick={() => input.current?.click()} disabled={busy} className="absolute bottom-0 right-0 bg-green-700 text-white rounded-full p-2 hover:bg-green-800" aria-label="Change profile picture"><Camera size={16} /></button>
          <input ref={input} type="file" accept=".jpg,.jpeg,.png,.webp" className="hidden" onChange={e => e.target.files?.[0] && upload(e.target.files[0])} />
        </div>
        <p className="font-semibold text-gray-900 mt-3">{user?.profile?.full_name}</p>
        <p className="text-xs text-gray-500">{user?.email}</p>
        {stats && <p className="text-xs text-gray-400 mt-1">Member since {new Date(stats.member_since).toLocaleDateString()}</p>}
        {busy && <p className="text-xs text-gray-500 mt-2">Uploading...</p>}
        {msg && <p className={`text-xs mt-2 ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.t}</p>}
      </div>
      <div className="card grid grid-cols-2 gap-3 text-center">
        {stats && <><div><p className="text-xl font-bold">{stats.detections}</p><p className="text-xs text-gray-500">Analyses</p></div>
          <div><p className="text-xl font-bold">{stats.categories}</p><p className="text-xs text-gray-500">Categories</p></div>
          <div><p className="text-xl font-bold">{stats.recycled_kg} kg</p><p className="text-xs text-gray-500">Logged recycling</p></div></>}
        {rw && <><div><p className="text-xl font-bold flex items-center justify-center gap-1"><Star size={16} className="text-yellow-500" />{rw.points}</p><p className="text-xs text-gray-500">Points</p></div>
          <div><p className="text-xl font-bold flex items-center justify-center gap-1"><Flame size={16} className="text-orange-500" />{rw.streak_days}</p><p className="text-xs text-gray-500">Day streak</p></div>
          <div><p className="text-xl font-bold flex items-center justify-center gap-1"><Trophy size={16} className="text-yellow-600" />{rw.badges.length}</p><p className="text-xs text-gray-500">Badges</p></div></>}
      </div>
      <div className="card space-y-1">
        <Link to="/dashboard/rewards" className="flex items-center gap-2 p-2 rounded-lg hover:bg-gray-50 text-sm"><Trophy size={16} />Badges, points & leaderboard privacy</Link>
        <Link to="/dashboard/notifications" className="flex items-center gap-2 p-2 rounded-lg hover:bg-gray-50 text-sm"><Bell size={16} />Notification preferences</Link>
        <button onClick={() => { logout(); navigate('/') }} className="w-full flex items-center gap-2 p-2 rounded-lg hover:bg-red-50 text-sm text-red-600"><LogOut size={16} />Logout</button>
      </div>
      <DeleteAccount />
    </div>
  )
}

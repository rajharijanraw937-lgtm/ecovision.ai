import { useState } from 'react'
import useSignOutOnArrival from '../hooks/useSignOutOnArrival'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Leaf, Eye, EyeOff, Mail, Lock, Loader2, ArrowRight, Recycle } from 'lucide-react'
import BackButton from '../components/auth/BackButton'
import EcoScene from '../components/auth/EcoScene'

/** The single sign-in page for every account. The server authenticates and returns the role; we route on that role. */
export default function LoginPage() {
  const { login } = useAuth()
  useSignOutOnArrival()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPw, setShowPw] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(''); setLoading(true)
    try {
      const u = await login(email.trim(), password)
      navigate(u.role === 'admin' ? '/admin/dashboard' : '/dashboard', { replace: true })
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { message?: string } } })?.response?.data?.message
      setError(msg || 'Login failed. Please check your email and password.')
    } finally { setLoading(false) }
  }

  const field = 'w-full rounded-xl border border-slate-200 bg-white pl-12 py-3.5 text-[#0F172A] placeholder:text-slate-500 shadow-sm outline-none transition focus:border-[#16A34A] focus:ring-4 focus:ring-[#16A34A]/15'
  return (
    <div className="relative min-h-screen bg-gradient-to-br from-[#ECFDF5] via-white to-emerald-100 flex items-center justify-center p-4 font-[Inter,ui-sans-serif,system-ui]">
      <BackButton />
      <EcoScene />
      <div className="relative z-10 w-full max-w-[460px] bg-white rounded-[24px] shadow-[0_25px_70px_-20px_rgba(6,78,59,0.35)] overflow-hidden">
        <div className="px-8 sm:px-12 pt-10">
          <div className="text-center mb-7">
            <p className="flex items-center justify-center gap-2 text-3xl sm:text-4xl font-extrabold text-[#064E3B]"><Leaf className="text-[#16A34A] fill-[#22c55e]" size={40} />EcoVision <span className="text-[#16A34A]">AI</span></p>
            <p className="text-slate-700 mt-3 leading-snug">Intelligent Waste Classification &amp;<br />Recycling Management System</p>
            <h1 className="text-3xl font-bold text-[#0F172A] mt-6">Sign In</h1>
            <p className="text-sm text-slate-600 mt-1">Enter your email and password to access your account</p>
          </div>
          {error && <div role="alert" className="bg-red-50 border border-red-100 text-red-700 text-sm rounded-xl p-3 mb-4">{error}</div>}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="relative">
              <label htmlFor="login-email" className="sr-only">Email Address</label>
              <Mail size={20} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-600" />
              <input id="login-email" type="email" value={email} onChange={e => setEmail(e.target.value)} required autoComplete="username" placeholder="Email Address" className={`${field} pr-3`} />
            </div>
            <div className="relative">
              <label htmlFor="login-password" className="sr-only">Password</label>
              <Lock size={20} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-600" />
              <input id="login-password" type={showPw ? 'text' : 'password'} value={password} onChange={e => setPassword(e.target.value)} required autoComplete="current-password" placeholder="Password" className={`${field} pr-12`} />
              <button type="button" onClick={() => setShowPw(!showPw)} aria-label={showPw ? 'Hide password' : 'Show password'}
                className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-600 hover:text-slate-800">{showPw ? <EyeOff size={20} /> : <Eye size={20} />}</button>
            </div>
            <button type="submit" disabled={loading} className="w-full flex items-center justify-center gap-2 rounded-xl bg-[#047334] hover:bg-[#064E3B] text-white text-lg font-semibold py-3.5 shadow-md transition disabled:opacity-70">
              {loading ? <><Loader2 size={20} className="animate-spin" />Signing in…</> : <>Login <ArrowRight size={20} /></>}
            </button>
          </form>
          <div className="text-right mt-4"><Link to="/forgot-password" className="text-sm font-semibold text-[#047334] hover:underline">Forgot Password?</Link></div>
          <p className="text-center text-sm text-slate-500 mt-3">New to EcoVision? <Link to="/register" className="text-[#16A34A] font-semibold hover:underline">Create an account</Link> · <Link to="/" className="hover:underline">Home</Link></p>
        </div>
        <svg aria-hidden="true" viewBox="0 0 460 90" className="block w-full mt-2">
          <path d="M0 60 C 120 30 240 40 340 55 S 430 45 460 50 V90 H0Z" fill="#d9f99d" /><path d="M0 75 C 150 55 300 80 460 65 V90 H0Z" fill="#a3e635" opacity=".7" />
          {[[150, 50, 0.8], [180, 45, 1], [370, 50, 0.8], [395, 45, 1]].map(([x, y, s]) => (
            <g key={x} transform={`translate(${x} ${y}) scale(${s})`}><rect x="-1.5" y="6" width="3" height="16" fill="#15803d" /><ellipse cx="0" cy="0" rx="8" ry="13" fill="#22c55e" /></g>))}
        </svg>
        <Recycle aria-hidden="true" className="absolute bottom-8 left-1/2 -translate-x-1/2 text-[#16A34A]" size={34} strokeWidth={2.5} />
      </div>
    </div>
  )
}

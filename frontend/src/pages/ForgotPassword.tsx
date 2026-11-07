import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Leaf, KeyRound } from 'lucide-react'
import BackButton from '../components/auth/BackButton'
import api from '../services/api'

/** User "Forgot password": no email service is configured, so the request goes to an administrator, who issues a temporary password. */
export function ForgotPassword() {
  const [email, setEmail] = useState('')
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)
  const [busy, setBusy] = useState(false)
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setMsg(null)
    try { setMsg({ ok: true, t: (await api.post('/password-reset/request', { email })).data.message }) }
    catch (err) { setMsg({ ok: false, t: (err as { response?: { data?: { message?: string } } })?.response?.data?.message || 'Could not send the request.' }) }
    finally { setBusy(false) }
  }
  return (
    <div className="relative min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center p-4">
      <BackButton />
      <div className="bg-white rounded-2xl shadow-lg p-8 w-full max-w-md">
        <div className="text-center mb-6">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-green-100 mb-3"><KeyRound className="text-green-700" size={26} /></div>
          <h1 className="text-2xl font-bold text-gray-900">Forgot password</h1>
          <p className="text-gray-500 text-sm mt-1">Enter your account email. An EcoVision administrator will verify the request and give you a temporary password.</p>
        </div>
        {msg && <div role="status" className={`text-sm rounded-lg p-3 mb-4 ${msg.ok ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-700'}`}>{msg.t}</div>}
        <form onSubmit={submit} className="space-y-4">
          <label className="block"><span className="label">Email address</span>
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} className="input-field" placeholder="you@example.com" required /></label>
          <button type="submit" disabled={busy} className="btn-primary w-full justify-center">{busy ? 'Sending…' : 'Request password reset'}</button>
        </form>
        <p className="text-center text-sm text-gray-500 mt-6"><Link to="/login" className="text-green-700 font-semibold hover:underline">Back to sign in</Link></p>
        <p className="text-center text-xs text-gray-400 mt-2 flex items-center justify-center gap-1"><Leaf size={12} />After signing in, change it in Profile &amp; Settings.</p>
      </div>
    </div>
  )
}

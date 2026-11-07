import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Trash2 } from 'lucide-react'
import api from '../../services/api'
import { useAuth } from '../../context/AuthContext'

export default function DeleteAccount() {
  const { logout } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const remove = async () => {
    if (!confirm('This permanently deletes your account, history, images, points and posts. Continue?')) return
    setBusy(true); setError('')
    try { await api.delete('/auth/account', { data: { password } }); logout(); navigate('/') }
    catch (e) { setError((e as { response?: { data?: { message?: string } } })?.response?.data?.message || 'Could not delete account.') } finally { setBusy(false) }
  }

  return (
    <div className="card border border-red-100">
      <h3 className="font-semibold text-red-700 flex items-center gap-2"><Trash2 size={16} />Delete my account</h3>
      <p className="text-xs text-gray-500 mt-1">Removes all your data from EcoVision AI. This cannot be undone.</p>
      {!open ? <button onClick={() => setOpen(true)} className="text-sm text-red-600 font-semibold hover:underline mt-2">Delete account…</button> : (
        <div className="mt-3 space-y-2">
          <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Enter your password to confirm" className="input-field" aria-label="Confirm password" />
          {error && <p className="text-xs text-red-600">{error}</p>}
          <div className="flex gap-2">
            <button onClick={remove} disabled={busy || !password} className="btn-danger text-sm py-1.5">{busy ? 'Deleting...' : 'Permanently delete'}</button>
            <button onClick={() => { setOpen(false); setPassword('') }} className="btn-secondary text-sm py-1.5">Cancel</button>
          </div>
        </div>
      )}
    </div>
  )
}

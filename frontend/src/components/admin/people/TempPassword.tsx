import { useState } from 'react'
import { KeyRound } from 'lucide-react'
import api from '../../../services/api'
import { Btn, errText } from '../ui'

/** Answers a user's "Forgot password" request: issue a one-time temporary password (shown once, never stored in plain text). */
export function TempPassword({ userId }: { userId: number }) {
  const [temp, setTemp] = useState<string | null>(null)
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  const issue = async () => {
    if (!confirm('Replace this user\'s password with a new temporary one?')) return
    setBusy(true); setErr('')
    try { setTemp((await api.post(`/password-reset/admin/${userId}`)).data.data.temporary_password) }
    catch (e) { setErr(errText(e, 'Could not reset the password.')) } finally { setBusy(false) }
  }
  return (
    <div className="mt-4 rounded-xl border border-slate-200 p-3 text-sm">
      <p className="font-semibold text-slate-800 flex items-center gap-1.5"><KeyRound size={15} />Password reset</p>
      {temp ? (
        <p className="mt-1">Temporary password: <code className="bg-green-50 text-green-800 px-1.5 py-0.5 rounded font-mono" aria-label="Temporary password">{temp}</code>
          <span className="block text-xs text-slate-500 mt-1">Shown only once. Give it to the user privately; they should change it in Profile &amp; Settings.</span></p>
      ) : (
        <div className="mt-1 flex items-center gap-3"><Btn tone="ghost" onClick={issue} disabled={busy}>{busy ? 'Resetting…' : 'Issue temporary password'}</Btn>
          <span className="text-xs text-slate-500">Use when the user asked via “Forgot Password”.</span></div>
      )}
      {err && <p className="text-rose-600 text-xs mt-1">{err}</p>}
    </div>
  )
}

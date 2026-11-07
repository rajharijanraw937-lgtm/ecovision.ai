import { useState } from 'react'
import { Flag } from 'lucide-react'
import api from '../../services/api'
import { REPORT_REASONS, errMsg } from './types'

export default function ReportButton({ itemType, itemId }: { itemType: 'post' | 'comment' | 'event'; itemId: number }) {
  const [open, setOpen] = useState(false)
  const [reason, setReason] = useState<string>('spam')
  const [details, setDetails] = useState('')
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState('')

  const submit = async () => {
    setBusy(true); setMsg('')
    try { await api.post('/community/reports', { item_type: itemType, item_id: itemId, reason, details }); setMsg('Reported. Thank you.'); setOpen(false) }
    catch (e) { setMsg(errMsg(e, 'Could not submit report.')) }
    finally { setBusy(false) }
  }

  if (msg && !open) return <span className="text-xs text-gray-500">{msg}</span>
  if (!open) return <button onClick={() => setOpen(true)} className="text-xs text-gray-400 hover:text-red-600 flex items-center gap-1"><Flag size={12} />Report</button>
  return (
    <div className="flex flex-wrap items-center gap-2 text-xs">
      <select value={reason} onChange={e => setReason(e.target.value)} className="border rounded px-2 py-1">
        {REPORT_REASONS.map(r => <option key={r} value={r}>{r}</option>)}
      </select>
      <input value={details} onChange={e => setDetails(e.target.value)} maxLength={500} placeholder="Details (optional)" className="border rounded px-2 py-1" />
      <button onClick={submit} disabled={busy} className="text-red-600 font-semibold disabled:opacity-50">{busy ? 'Sending...' : 'Submit'}</button>
      <button onClick={() => setOpen(false)} className="text-gray-500">Cancel</button>
      {msg && <span className="text-red-600">{msg}</span>}
    </div>
  )
}

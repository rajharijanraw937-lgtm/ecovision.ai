import { useState } from 'react'
import api from '../../services/api'
import { errMsg } from './types'

const CATS = ['', 'plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'trash']
const EMPTY = { title: '', description: '', target_category: '', target_count: '20', start_date: '', end_date: '' }

export default function ChallengeCreateForm({ onCreated }: { onCreated?: () => void }) {
  const [f, setF] = useState(EMPTY)
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null)
  const set = (k: keyof typeof EMPTY) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => setF({ ...f, [k]: e.target.value })

  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setMsg(null)
    try { await api.post('/admin/community/challenges', { ...f, target_count: Number(f.target_count) }); setF(EMPTY); setMsg({ ok: true, text: 'Challenge created and visible in Community → Challenges.' }); onCreated?.() }
    catch (err) { setMsg({ ok: false, text: errMsg(err, 'Could not create challenge.') }) } finally { setBusy(false) }
  }

  return (
    <form onSubmit={submit} className="card space-y-3 h-fit">
      <h3 className="font-semibold text-gray-900">Create community challenge</h3>
      <input value={f.title} onChange={set('title')} maxLength={120} placeholder="Title (e.g. Plastic-free week)" className="input-field" required />
      <textarea value={f.description} onChange={set('description')} rows={2} placeholder="Description" className="input-field" />
      <div className="grid grid-cols-2 gap-2">
        <select value={f.target_category} onChange={set('target_category')} className="input-field">{CATS.map(c => <option key={c} value={c}>{c || 'Any category'}</option>)}</select>
        <input type="number" min={1} value={f.target_count} onChange={set('target_count')} className="input-field" placeholder="Target count" required />
        <label className="text-xs text-gray-600">Start<input type="datetime-local" value={f.start_date} onChange={set('start_date')} className="input-field mt-1" required /></label>
        <label className="text-xs text-gray-600">End<input type="datetime-local" value={f.end_date} onChange={set('end_date')} className="input-field mt-1" required /></label>
      </div>
      {msg && <p className={`text-sm ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.text}</p>}
      <button type="submit" disabled={busy} className="btn-primary w-full justify-center">{busy ? 'Creating...' : 'Create challenge'}</button>
    </form>
  )
}

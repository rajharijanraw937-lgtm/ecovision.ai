import { useEffect, useState } from 'react'
import { HelpCircle, CheckCircle2 } from 'lucide-react'
import api from '../../services/api'
import GuideDetails from '../recycling/GuideDetails'

const LABEL: Record<string, string> = { e_waste: 'E-waste', trash: 'General waste', other: 'Something else' }
const STATUS_LABEL: Record<string, string> = { new: 'pending review', approved: 'approved', rejected: 'not approved' }

/** "Wrong result? Tell us what it is" — saves the correction and immediately shows the right guide. */
export default function CorrectionPicker({ predictionId, uncertain }: { predictionId: number; uncertain: boolean }) {
  const [choices, setChoices] = useState<string[]>([])
  const [open, setOpen] = useState(uncertain)
  const [value, setValue] = useState('')
  const [note, setNote] = useState('')
  const [saved, setSaved] = useState<{ guide: string | null; label: string; status: string; reviewNote: string | null } | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/feedback/choices').then(r => setChoices(r.data.data)).catch(() => {})
    api.get(`/feedback/mine/${predictionId}`).then(r => r.data.data && setSaved({
      guide: r.data.data.correct_category === 'other' ? null : r.data.data.correct_category,
      label: r.data.data.correct_category, status: r.data.data.status, reviewNote: r.data.data.review_note,
    })).catch(() => {})
  }, [predictionId])

  const submit = async () => {
    setBusy(true); setError('')
    try { const r = await api.post('/feedback', { prediction_id: predictionId, correct_category: value, note }); setSaved({ guide: r.data.data.guide_category, label: value, status: 'new', reviewNote: null }); setOpen(false) }
    catch (e) { setError((e as { response?: { data?: { message?: string } } })?.response?.data?.message || 'Could not save correction.') } finally { setBusy(false) }
  }

  if (saved) return (
    <div className="space-y-3">
      <p className="text-sm bg-green-50 text-green-800 rounded-lg p-3 flex items-center gap-2">
        <CheckCircle2 size={16} />
        Thanks — saved as <strong className="capitalize">{LABEL[saved.label] || saved.label}</strong> · {STATUS_LABEL[saved.status] || saved.status}
        {saved.reviewNote && <span className="text-green-700"> ({saved.reviewNote})</span>}
      </p>
      {saved.guide && saved.status !== 'rejected' && <GuideDetails category={saved.guide} />}
    </div>
  )
  if (!open) return <button onClick={() => setOpen(true)} className="text-sm text-gray-600 hover:text-green-700 flex items-center gap-1"><HelpCircle size={15} />Wrong result? Tell us what it is</button>
  return (
    <div className="card border border-yellow-200 bg-yellow-50/40 space-y-2">
      <p className="text-sm font-medium text-gray-900">{uncertain ? 'Not sure what this is? Pick the material to get the right recycling guide:' : 'What is this item actually made of?'}</p>
      <div className="flex flex-wrap gap-1.5">
        {choices.map(c => <button key={c} onClick={() => setValue(c)} className={`px-3 py-1 rounded-full text-xs capitalize ${value === c ? 'bg-green-700 text-white' : 'bg-white border text-gray-700'}`}>{LABEL[c] || c}</button>)}
      </div>
      <input value={note} onChange={e => setNote(e.target.value)} maxLength={300} placeholder="Optional: what is it? (e.g. rubber slipper)" className="input-field text-sm" />
      {error && <p className="text-xs text-red-600">{error}</p>}
      <div className="flex gap-2">
        <button onClick={submit} disabled={!value || busy} className="btn-primary text-sm py-1.5">{busy ? 'Saving...' : 'Save & show guide'}</button>
        {!uncertain && <button onClick={() => setOpen(false)} className="btn-secondary text-sm py-1.5">Cancel</button>}
      </div>
    </div>
  )
}

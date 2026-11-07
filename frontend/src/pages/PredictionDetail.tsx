import { useEffect, useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { ArrowLeft, Trash2, MapPin, Scale, ImageOff } from 'lucide-react'
import api from '../services/api'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import GuideDetails from '../components/recycling/GuideDetails'
import StatusBadge from '../components/history/StatusBadge'
import { useAuthImage } from '../utils/authFiles'
import CorrectionPicker from '../components/detection/CorrectionPicker'

interface Detail {
  id: number; predicted_category: string; confidence: number | null; top_predictions: { category: string; confidence: number }[] | null
  is_confident: boolean; source: string; weight_kg: number | null; created_at: string; status: string; disposal: string; has_image: boolean
}

export default function PredictionDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [d, setD] = useState<Detail | null>(null)
  const [error, setError] = useState('')
  const [weight, setWeight] = useState('')
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null)
  const [busy, setBusy] = useState(false)
  const img = useAuthImage(d?.has_image ? `/history/${id}/image` : null)

  useEffect(() => {
    api.get(`/history/${id}`).then(r => { setD(r.data.data); setWeight(r.data.data.weight_kg ? String(r.data.data.weight_kg) : '') })
      .catch(e => setError(e?.response?.status === 404 ? 'This record was not found.' : 'Could not load this record.'))
  }, [id])

  const saveWeight = async () => {
    setBusy(true); setMsg(null)
    try { const r = await api.put(`/history/${id}/weight`, { weight_kg: Number(weight) }); setD(r.data.data); setMsg({ ok: true, text: 'Weight saved — it now counts towards your environmental impact.' }) }
    catch (e) { setMsg({ ok: false, text: (e as { response?: { data?: { message?: string } } })?.response?.data?.message || 'Could not save weight.' }) } finally { setBusy(false) }
  }
  const remove = async () => {
    if (!confirm('Delete this record and its image?')) return
    try { await api.delete(`/history/${id}`); navigate('/dashboard/history') } catch { setMsg({ ok: false, text: 'Could not delete.' }) }
  }

  if (error) return <div className="card text-gray-600">{error} <Link to="/dashboard/history" className="text-green-700 underline">Back to history</Link></div>
  if (!d) return <div className="flex justify-center py-12"><LoadingSpinner size="lg" /></div>

  return (
    <div className="space-y-4 max-w-4xl">
      <button onClick={() => navigate(-1)} className="flex items-center gap-2 text-gray-500 hover:text-gray-700 text-sm"><ArrowLeft size={16} />Back</button>
      <div className="card grid md:grid-cols-2 gap-6">
        <div className="bg-gray-100 rounded-xl flex items-center justify-center min-h-56 overflow-hidden">
          {img ? <img src={img} alt="Analyzed waste" className="max-h-80 object-contain" /> : <div className="text-gray-400 text-sm text-center"><ImageOff className="mx-auto mb-1" />Image not available</div>}
        </div>
        <div>
          <p className="text-xs text-gray-400">{new Date(d.created_at).toLocaleString()} · {d.source === 'camera' ? 'Live camera' : 'Upload'}</p>
          <h1 className="text-2xl font-bold capitalize text-gray-900 mt-1">{d.is_confident ? d.predicted_category.replace('_', ' ') : 'Uncertain'}</h1>
          <div className="flex flex-wrap gap-2 my-2"><StatusBadge status={d.status} /><span className="badge bg-gray-100 text-gray-700">{d.confidence ?? 0}% confidence</span></div>
          {d.top_predictions && d.top_predictions.length > 0 && (
            <div className="space-y-1 mt-3">
              {d.top_predictions.map(t => (
                <div key={t.category} className="flex items-center gap-2 text-xs"><span className="w-20 capitalize text-gray-600">{t.category}</span>
                  <div className="flex-1 h-2 bg-gray-100 rounded-full"><div className="h-2 bg-green-500 rounded-full" style={{ width: `${Math.round(t.confidence * 100)}%` }} /></div>
                  <span className="w-10 text-right text-gray-500">{Math.round(t.confidence * 100)}%</span></div>
              ))}
            </div>
          )}
          <p className="text-sm text-gray-700 bg-green-50 rounded-lg p-3 mt-4"><strong>Disposal:</strong> {d.disposal}</p>
          <div className="flex items-end gap-2 mt-4">
            <label className="text-xs text-gray-600 flex-1">Weight (kg) — optional, used for impact estimates
              <input type="number" min={0} max={1000} step="0.01" value={weight} onChange={e => setWeight(e.target.value)} className="input-field mt-1" placeholder="e.g. 0.25" /></label>
            <button onClick={saveWeight} disabled={busy || weight === ''} className="btn-secondary"><Scale size={15} />Save</button>
          </div>
          {msg && <p className={`text-xs mt-2 ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.text}</p>}
          <div className="flex flex-wrap gap-2 mt-4">
            {d.is_confident && <button onClick={() => navigate(`/dashboard/centres?material=${d.predicted_category}`)} className="btn-primary"><MapPin size={15} />Find recycling centres</button>}
            <button onClick={remove} className="btn-danger flex items-center gap-1"><Trash2 size={15} />Delete</button>
          </div>
        </div>
      </div>
      <CorrectionPicker predictionId={d.id} uncertain={!d.is_confident} />
      {d.is_confident && <GuideDetails category={d.predicted_category} />}
    </div>
  )
}

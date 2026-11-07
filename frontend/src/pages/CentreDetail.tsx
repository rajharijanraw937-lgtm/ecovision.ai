import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { MapPin, Phone, Globe, CheckCircle, ArrowLeft, Heart } from 'lucide-react'
import api from '../services/api'
import { RecyclingCentre } from '../types'
import LoadingSpinner from '../components/shared/LoadingSpinner'

export default function CentreDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [centre, setCentre] = useState<RecyclingCentre | null>(null)
  const [loading, setLoading] = useState(true)
  const [saved, setSaved] = useState(false)
  const [msg, setMsg] = useState('')

  useEffect(() => {
    api.get(`/centres/${id}`).then(r => setCentre(r.data.data)).finally(() => setLoading(false))
  }, [id])

  const saveFavourite = async () => {
    try {
      await api.post('/centres/favourites', { centre_id: Number(id) })
      setSaved(true); setMsg('Saved to favourites!')
    } catch { setMsg('Already saved or error occurred.') }
  }

  if (loading) return <div className="flex justify-center py-12"><LoadingSpinner size="lg" /></div>
  if (!centre) return <div className="text-gray-500">Centre not found.</div>

  const mapsUrl = `https://www.google.com/maps/dir/?api=1&destination=${centre.latitude},${centre.longitude}`

  return (
    <div className="max-w-2xl">
      <button onClick={() => navigate(-1)} className="flex items-center gap-2 text-gray-500 hover:text-gray-700 text-sm mb-4"><ArrowLeft size={16} />Back</button>
      <div className="card mb-4">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h1 className="text-xl font-bold text-gray-900">{centre.name}</h1>
            {centre.is_verified
              ? <span className="badge bg-green-100 text-green-700 gap-1 mt-1"><CheckCircle size={11} />Verified centre</span>
              : <span className="badge bg-yellow-100 text-yellow-700 mt-1">Unverified – information may be outdated</span>}
          </div>
        </div>
        {centre.address && <div className="flex items-center gap-2 text-sm text-gray-600 mb-2"><MapPin size={15} />{centre.address}, {centre.city}</div>}
        {centre.phone && centre.is_verified && <div className="flex items-center gap-2 text-sm text-gray-600 mb-2"><Phone size={15} />{centre.phone}</div>}
        {centre.website && (
          <div className="flex items-center gap-2 text-sm mb-2">
            <Globe size={15} />
            <a href={centre.website} target="_blank" rel="noopener noreferrer" className="text-green-700 hover:underline">{centre.website}</a>
          </div>
        )}
        {centre.data_source && (
          <p className="text-xs text-gray-400 mt-2">
            Data source: {centre.data_source} · Last updated: {centre.last_updated ? new Date(centre.last_updated).toLocaleDateString() : 'Unknown'}
          </p>
        )}
        {centre.materials.length > 0 && (
          <div className="mt-4">
            <h3 className="text-sm font-semibold text-gray-700 mb-2">Accepted Materials</h3>
            <div className="flex flex-wrap gap-2">{centre.materials.map(m => <span key={m.id} className="badge bg-green-100 text-green-700">{m.material_name}</span>)}</div>
          </div>
        )}
      </div>
      {msg && <div className="bg-green-50 text-green-700 rounded-lg p-3 text-sm mb-4">{msg}</div>}
      <div className="flex flex-wrap gap-3">
        <a href={mapsUrl} target="_blank" rel="noopener noreferrer" className="btn-primary"><MapPin size={16} />Get Directions</a>
        {centre.phone && centre.is_verified && <a href={`tel:${centre.phone}`} className="btn-secondary"><Phone size={16} />Call Centre</a>}
        <button onClick={saveFavourite} disabled={saved} className="btn-secondary"><Heart size={16} />{saved ? 'Saved' : 'Save Favourite'}</button>
      </div>
    </div>
  )
}

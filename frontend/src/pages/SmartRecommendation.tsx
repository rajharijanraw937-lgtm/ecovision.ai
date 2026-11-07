import { useEffect, useState } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { Sparkles, ScanLine } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import RecycleRecommendation from '../components/detection/RecycleRecommendation'
import GuideDetails from '../components/recycling/GuideDetails'
import RecycledThisForm from '../components/myrecycling/RecycledThisForm'
import { MATERIALS } from '../components/myrecycling/options'

interface Latest { id: number; predicted_category: string | null; is_confident: boolean; created_at: string }

/** Smart AI Recycling Recommendation: bin, how-to steps and nearby acceptance for my latest AI result (or any material I pick). */
export default function SmartRecommendation() {
  const [params, setParams] = useSearchParams()
  const [latest, setLatest] = useState<Latest | null | undefined>(undefined)
  useEffect(() => {
    api.get('/history/', { params: { per_page: 10, sort: 'newest' } })
      .then(r => setLatest(r.data.data.items.find((p: Latest) => p.is_confident && p.predicted_category) || null)).catch(() => setLatest(null))
  }, [])
  const category = params.get('material') || latest?.predicted_category || ''
  const fromAi = !params.get('material') && !!latest

  return (
    <div className="space-y-4 max-w-3xl">
      <PageHeader title="Smart Recycling Recommendation" subtitle="Which bin, how to recycle it, and whether nearby centres accept it" />
      <div className="card flex flex-wrap items-end gap-3">
        <label className="block"><span className="label">Material</span>
          <select value={category} onChange={e => setParams({ material: e.target.value })} className="input-field capitalize w-48">
            <option value="" disabled>Choose a material</option>{MATERIALS.map(m => <option key={m} value={m}>{m}</option>)}</select></label>
        <Link to="/dashboard/detect" className="btn-secondary"><ScanLine size={18} />Analyze a new item</Link>
        {latest === undefined ? <p className="text-sm text-gray-500">Loading your latest AI result…</p>
          : fromAi ? <p className="text-sm text-green-700 flex items-center gap-1"><Sparkles size={15} />From your latest AI detection ({new Date(latest!.created_at).toLocaleDateString()})</p>
          : !latest && !category && <p className="text-sm text-gray-500">No confident AI result yet — analyze an item or choose a material.</p>}
      </div>
      {category && <>
        <RecycleRecommendation key={category} category={category} />
        <GuideDetails category={category} />
        <div className="card"><h3 className="font-semibold text-gray-900 mb-3">I recycled this</h3>
          <RecycledThisForm key={category} material={category} predictionId={fromAi ? latest!.id : undefined} /></div>
      </>}
    </div>
  )
}

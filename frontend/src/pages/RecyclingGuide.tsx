import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Lightbulb } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import LoadingSpinner from '../components/shared/LoadingSpinner'
import GuideDetails, { REGIONS, getRegion } from '../components/recycling/GuideDetails'
import ItemSearch, { ItemHit } from '../components/recycling/ItemSearch'
import { WasteCategory } from '../types'

export default function RecyclingGuide() {
  const [categories, setCategories] = useState<WasteCategory[]>([])
  const [loading, setLoading] = useState(true)
  const [searchParams] = useSearchParams()
  const [selected, setSelected] = useState<string | null>(searchParams.get('category'))
  const [region, setRegion] = useState(getRegion())
  const [hit, setHit] = useState<ItemHit | null>(null)

  useEffect(() => { api.get('/recycling/guides').then(r => setCategories(r.data.data)).finally(() => setLoading(false)) }, [])
  useEffect(() => { const c = searchParams.get('category'); if (c) setSelected(c) }, [searchParams])

  const changeRegion = (r: string) => { setRegion(r); localStorage.setItem('ecovision_region', r) }
  const pickItem = (h: ItemHit) => { setHit(h); setSelected(h.category) }

  if (loading) return <div className="flex justify-center py-12"><LoadingSpinner size="lg" /></div>

  return (
    <div>
      <PageHeader title="Recycling Guide" subtitle="How to sort, clean and recycle every type of waste"
        action={<label className="text-sm text-gray-600 flex items-center gap-2">Rules for
          <select value={region} onChange={e => changeRegion(e.target.value)} className="input-field w-36 py-1.5">{Object.entries(REGIONS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>} />
      <div className="max-w-2xl mb-6"><ItemSearch onPick={pickItem} /></div>
      {hit && (
        <div className="flex items-start gap-2 bg-yellow-50 border border-yellow-200 rounded-lg p-3 mb-6 text-sm text-yellow-900 max-w-3xl">
          <Lightbulb size={16} className="mt-0.5 flex-shrink-0" />
          <div><strong className="capitalize">{hit.item}</strong> → {hit.category_display}. {hit.note}</div>
        </div>
      )}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-6">
        {categories.map(cat => (
          <button key={cat.id} onClick={() => { setSelected(cat.name); setHit(null) }}
            className={`card p-4 text-left hover:shadow-md transition-all border-2 ${selected === cat.name ? 'border-green-500 bg-green-50' : 'border-transparent'}`}>
            <div className="flex items-center gap-2 mb-1"><div className="w-3 h-3 rounded-full" style={{ backgroundColor: cat.color_code }} /><span className="text-sm font-semibold">{cat.display_name}</span></div>
            <p className="text-xs text-gray-500 line-clamp-2">{cat.description}</p>
            <span className={`mt-2 inline-flex text-xs px-2 py-0.5 rounded-full font-medium ${cat.is_recyclable ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>{cat.is_recyclable ? 'Recyclable' : 'Non-recyclable'}</span>
          </button>
        ))}
      </div>
      {selected ? <GuideDetails category={selected} region={region} /> : <div className="card text-center text-gray-500 py-10 max-w-3xl">Search an item or choose a category to see detailed recycling instructions.</div>}
    </div>
  )
}

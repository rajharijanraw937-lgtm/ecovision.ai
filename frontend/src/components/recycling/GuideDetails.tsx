import { useEffect, useState } from 'react'
import { Recycle, Landmark } from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../shared/LoadingSpinner'
import { Section, Chips, Checklist, Steps, Mistakes } from './GuideSections'

interface Guide {
  material_type: string; is_recyclable: boolean
  items_included?: string[]; can_recycle?: string[]; cannot_recycle?: string[]
  preparation_steps?: string[]; what_to_avoid?: string[]; common_mistakes?: string[]
  where_to_recycle?: string; disposal_locations?: string[]; recycled_products?: string[]
  environmental_benefits?: string; local_notes?: string | null; sources?: string[]
}

export const REGIONS: Record<string, string> = { IN: 'India', general: 'General', AU: 'Australia' }
export const getRegion = () => localStorage.getItem('ecovision_region') || 'IN'

export default function GuideDetails({ category, region }: { category: string; region?: string }) {
  const [guide, setGuide] = useState<Guide | null>(null)
  const [loading, setLoading] = useState(true)
  const reg = region || getRegion()

  useEffect(() => {
    setLoading(true)
    api.get(`/recycling/guides/${category}?region=${reg}`)
      .then(r => setGuide(r.data.data?.guides?.[0] || null))
      .catch(() => setGuide(null))
      .finally(() => setLoading(false))
  }, [category, reg])

  if (loading) return <div className="card max-w-3xl flex justify-center py-8"><LoadingSpinner /></div>
  if (!guide) return <div className="card max-w-3xl text-center py-8 text-gray-500">No detailed guide for this category. Please check your municipal guidelines.</div>

  return (
    <div id="how-to-recycle" className="card max-w-3xl scroll-mt-4">
      <h2 className="text-lg font-bold text-gray-900 mb-1 flex items-center gap-2"><Recycle size={20} className="text-green-700" />{guide.material_type}</h2>
      <div className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold mb-4 ${guide.is_recyclable ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
        {guide.is_recyclable ? 'Recyclable' : 'Not recyclable in normal streams'}
      </div>
      {guide.local_notes && (
        <div className="bg-blue-50 border border-blue-100 rounded-lg p-3 mb-5 text-sm text-blue-900">
          <p className="font-semibold flex items-center gap-1.5 mb-1"><Landmark size={15} />Local rules — {REGIONS[reg] || reg}</p>{guide.local_notes}
        </div>
      )}
      {guide.items_included?.length ? <Section title="What belongs here"><Chips items={guide.items_included} tone="gray" /></Section> : null}
      <div className="grid md:grid-cols-2 gap-x-6">
        {guide.can_recycle?.length ? <Section title="Can be recycled"><Checklist items={guide.can_recycle} ok /></Section> : null}
        {guide.cannot_recycle?.length ? <Section title="Cannot be recycled"><Checklist items={guide.cannot_recycle} ok={false} /></Section> : null}
      </div>
      <Section title="How to clean, prepare & recycle — step by step"><Steps items={guide.preparation_steps} /></Section>
      {(guide.common_mistakes?.length || guide.what_to_avoid?.length) ? <Section title="Common mistakes to avoid"><Mistakes items={guide.common_mistakes?.length ? guide.common_mistakes : guide.what_to_avoid} /></Section> : null}
      <Section title="Where to dispose">
        {guide.where_to_recycle && <p className="text-sm text-gray-600 mb-2">{guide.where_to_recycle}</p>}
        <Chips items={guide.disposal_locations} />
      </Section>
      {guide.recycled_products?.length ? <Section title="Can be recycled into"><Chips items={guide.recycled_products} /></Section> : null}
      {guide.environmental_benefits && <Section title="Environmental benefits"><p className="text-sm text-gray-600">{guide.environmental_benefits}</p></Section>}
      {guide.sources?.length ? <p className="text-xs text-gray-400">Sources: {guide.sources.join('; ')}</p> : null}
      <p className="text-xs text-gray-400 mt-1">General guidance — local municipal rules vary. Always check what your area accepts.</p>
    </div>
  )
}

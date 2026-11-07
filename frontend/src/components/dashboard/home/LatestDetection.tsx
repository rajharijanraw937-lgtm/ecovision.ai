import { Link } from 'react-router-dom'
import { ScanLine, Recycle, Ban, Zap, HelpCircle, Info, ImageOff } from 'lucide-react'
import { useAuthImage } from '../../../utils/authFiles'

interface Item { id: number; predicted_category: string; confidence: number | null; is_confident: boolean; status: string; image_filename?: string | null; created_at: string }

const STATUS: Record<string, { label: string; cls: string; icon: typeof Recycle }> = {
  recyclable: { label: 'Recyclable', cls: 'bg-green-700 text-white', icon: Recycle },
  non_recyclable: { label: 'Not recyclable', cls: 'bg-red-600 text-white', icon: Ban },
  special: { label: 'Special disposal', cls: 'bg-amber-500 text-white', icon: Zap },
}

/** The user's most recent real classification (not a sample), with its recycling recommendation. */
export default function LatestDetection({ item, tip }: { item?: Item; tip: string | null }) {
  const img = useAuthImage(item?.image_filename ? `/history/${item.id}/image` : null)
  const st = item && item.is_confident ? STATUS[item.status] : undefined
  const Icon = st?.icon || HelpCircle
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
      <div className="flex items-start gap-3 mb-4">
        <ScanLine className="text-green-700 mt-0.5" size={28} />
        <div><h3 className="text-lg font-bold text-gray-900">AI Waste Detection</h3><p className="text-sm text-gray-500">Upload an image or use live camera to classify waste instantly.</p></div>
      </div>
      {!item ? (
        <div className="text-center py-8 text-gray-500 text-sm">No detections yet. <Link to="/dashboard/detect" className="text-green-700 font-semibold underline">Analyze your first item</Link>.</div>
      ) : (
        <div className="grid sm:grid-cols-[180px_1fr] gap-4">
          <Link to={`/dashboard/history/${item.id}`} className="relative h-44 rounded-xl bg-gray-50 border border-dashed border-green-200 flex items-center justify-center overflow-hidden">
            {img ? <img src={img} alt="Your latest analysed item" className="max-h-full object-contain" /> : <ImageOff className="text-gray-300" />}
            {['top-2 left-2 border-t-2 border-l-2', 'top-2 right-2 border-t-2 border-r-2', 'bottom-2 left-2 border-b-2 border-l-2', 'bottom-2 right-2 border-b-2 border-r-2'].map(c => <span key={c} className={`absolute w-5 h-5 border-green-700 ${c}`} />)}
          </Link>
          <div className="rounded-xl bg-green-50/70 p-4">
            <p className="text-xs text-gray-600">Latest classification · {new Date(item.created_at).toLocaleDateString()}</p>
            <p className="text-2xl font-extrabold text-gray-900 capitalize">{item.is_confident ? item.predicted_category.replace('_', ' ') : 'Not sure'}</p>
            <div className="flex flex-wrap items-center gap-3 mt-2">
              <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-semibold ${st?.cls || 'bg-gray-200 text-gray-700'}`}><Icon size={15} />{st?.label || 'Needs your check'}</span>
              <span className="text-sm text-gray-700">Confidence: <b>{item.confidence ?? '—'}%</b></span>
            </div>
            {tip && <><p className="font-semibold text-gray-900 mt-3 text-sm">Recommendation:</p><p className="text-sm text-gray-700 flex gap-1.5"><Info size={15} className="mt-0.5 shrink-0" />{tip}</p></>}
          </div>
        </div>
      )}
    </div>
  )
}

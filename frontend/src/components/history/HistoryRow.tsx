import { Link } from 'react-router-dom'
import { Trash2, ImageOff, ChevronRight } from 'lucide-react'
import StatusBadge from './StatusBadge'
import { useAuthImage } from '../../utils/authFiles'

export interface HistoryItem {
  id: number; predicted_category: string; confidence: number | null; is_confident: boolean; source: string
  created_at: string; status: string; disposal: string; has_image: boolean
  correction?: { category: string; status: 'new' | 'approved' | 'rejected' | string } | null
}

const CORR: Record<string, string> = { new: 'bg-amber-100 text-amber-800', approved: 'bg-green-100 text-green-800', rejected: 'bg-red-100 text-red-700' }
const CORR_LABEL: Record<string, string> = { new: 'pending review', approved: 'approved', rejected: 'not approved' }

export default function HistoryRow({ item, onDelete, deleting }: { item: HistoryItem; onDelete: () => void; deleting: boolean }) {
  const img = useAuthImage(item.has_image ? `/history/${item.id}/image` : null)
  return (
    <div className="card p-3 flex items-center gap-3">
      <div className="w-16 h-16 rounded-lg bg-gray-100 flex-shrink-0 overflow-hidden flex items-center justify-center">
        {img ? <img src={img} alt="" className="w-full h-full object-cover" /> : <ImageOff size={18} className="text-gray-300" />}
      </div>
      <Link to={`/dashboard/history/${item.id}`} className="flex-1 min-w-0">
        <div className="flex flex-wrap items-center gap-2">
          <span className="font-semibold capitalize text-gray-900">{item.is_confident ? item.predicted_category.replace('_', ' ') : 'Uncertain'}</span>
          <StatusBadge status={item.status} />
          <span className="text-xs text-gray-500">{item.confidence ?? 0}%</span>
          <span className="badge bg-gray-100 text-gray-500">{item.source}</span>
          {item.correction && <span className={`badge ${CORR[item.correction.status] || 'bg-gray-100 text-gray-600'}`} title="Your correction">Corrected → <span className="capitalize ml-0.5">{item.correction.category.replace('_', ' ')}</span>&nbsp;· {CORR_LABEL[item.correction.status] || item.correction.status}</span>}
        </div>
        <p className="text-xs text-gray-500 truncate mt-0.5">{item.disposal}</p>
        <p className="text-xs text-gray-400">{new Date(item.created_at).toLocaleString()}</p>
      </Link>
      <Link to={`/dashboard/history/${item.id}`} className="text-green-700 p-1.5 hidden sm:block" aria-label="View details"><ChevronRight size={18} /></Link>
      <button onClick={onDelete} disabled={deleting} className="text-red-400 hover:text-red-600 p-1.5 rounded hover:bg-red-50" aria-label="Delete"><Trash2 size={16} /></button>
    </div>
  )
}

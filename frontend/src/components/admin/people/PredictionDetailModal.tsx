import { Modal, Tag, Btn } from '../ui'
import { AdminPrediction } from './PredictionTypes'
import { useAuthImage } from '../../../utils/authFiles'

export function PredictionDetailModal({ p, onClose, onDelete, deleting }: { p: AdminPrediction; onClose: () => void; onDelete: () => void; deleting: boolean }) {
  const url = useAuthImage(p.has_image ? `/admin/predictions-manage/${p.id}/image` : null)
  return (
    <Modal title={`Prediction #${p.id}`} onClose={onClose} wide>
      <div className="grid sm:grid-cols-2 gap-5">
        <div>
          {p.has_image
            ? (url ? <img src={url} alt="" className="w-full rounded-xl border border-slate-200 object-cover max-h-72" /> : <div className="w-full h-56 rounded-xl bg-slate-100 animate-pulse" />)
            : <div className="w-full h-56 rounded-xl bg-slate-100 flex items-center justify-center text-slate-400 text-sm">No image</div>}
        </div>
        <div>
          <div className="flex items-center gap-2 mb-2">
            <Tag tone={p.is_confident ? 'green' : 'amber'}>{p.predicted_category}</Tag>
            <span className="text-sm text-slate-500">{p.confidence}%</span>
          </div>
          {p.correction && <Tag tone="rose">→ {p.correction}</Tag>}
          <p className="text-sm text-slate-600 mt-2">User: {p.user_email}</p>
          <p className="text-sm text-slate-600">Source: {p.source}</p>
          <p className="text-sm text-slate-500">{new Date(p.created_at).toLocaleString()}</p>
          <h4 className="text-sm font-semibold text-slate-800 mt-4 mb-2">Top predictions</h4>
          <div className="space-y-1.5">
            {p.top_predictions.map(t => (
              <div key={t.category} className="flex items-center gap-2 text-sm">
                <span className="w-24 capitalize text-slate-700">{t.category}</span>
                <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden"><div className="h-full bg-green-500" style={{ width: `${Math.round(t.confidence * 100)}%` }} /></div>
                <span className="w-10 text-right text-slate-500">{Math.round(t.confidence * 100)}%</span>
              </div>
            ))}
          </div>
          <Btn tone="danger" className="mt-5" disabled={deleting} onClick={onDelete}>{deleting ? 'Deleting…' : 'Delete prediction'}</Btn>
        </div>
      </div>
    </Modal>
  )
}

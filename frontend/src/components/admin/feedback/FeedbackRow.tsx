import { useState } from 'react'
import { Btn, Tag } from '../ui'
import { FeedbackThumb } from '../people/FeedbackThumb'
import { FeedbackItem } from './types'
import { RejectModal } from './RejectModal'
import { ImageZoomModal } from './ImageZoomModal'

const STATUS_TONE = { new: 'green', approved: 'emerald', rejected: 'rose' } as const

export function FeedbackRow({ f, busy, onApprove, onReject, onAddToDataset }: {
  f: FeedbackItem
  busy: boolean
  onApprove: (f: FeedbackItem) => void
  onReject: (f: FeedbackItem, note: string) => void
  onAddToDataset: (f: FeedbackItem) => void
}) {
  const [rejecting, setRejecting] = useState(false)
  const [zoomed, setZoomed] = useState(false)
  const thumbPath = `/admin/predictions-manage/${f.prediction_id}/image`

  return (
    <div className="flex items-start gap-4 bg-slate-50 rounded-xl p-3">
      <button onClick={() => setZoomed(true)} className="shrink-0" aria-label="Enlarge image">
        <FeedbackThumb path={thumbPath} />
      </button>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1 flex-wrap">
          <Tag tone="amber">AI: {f.predicted_category || 'unknown'}{f.confidence != null ? ` (${f.confidence}%)` : ''}</Tag>
          <span className="text-slate-400">→</span>
          <Tag tone="emerald">User: {f.correct_category}</Tag>
          <Tag tone={STATUS_TONE[f.status]}>{f.status}</Tag>
          {f.in_dataset && <Tag tone="slate">In dataset</Tag>}
        </div>
        {f.note && <p className="text-sm text-slate-600">"{f.note}"</p>}
        <p className="text-xs text-slate-400">{f.user_email} · {new Date(f.created_at).toLocaleString()}</p>
        {f.status !== 'new' && (
          <p className="text-xs text-slate-500 mt-1">
            Reviewed by {f.reviewer_email || 'admin'}{f.reviewed_at ? ` on ${new Date(f.reviewed_at).toLocaleString()}` : ''}
            {f.review_note && <> — <span className="italic">"{f.review_note}"</span></>}
          </p>
        )}
      </div>
      <div className="flex flex-col gap-2 shrink-0">
        {f.status === 'new' && (
          <>
            <Btn tone="success" disabled={busy} onClick={() => onApprove(f)}>{busy ? 'Saving…' : 'Approve'}</Btn>
            <Btn tone="danger" disabled={busy} onClick={() => setRejecting(true)}>Reject</Btn>
          </>
        )}
        {f.status === 'approved' && !f.in_dataset && (
          <Btn tone="ghost" disabled={busy} onClick={() => onAddToDataset(f)}>{busy ? 'Saving…' : 'Add to dataset'}</Btn>
        )}
      </div>
      {rejecting && <RejectModal busy={busy} onClose={() => setRejecting(false)} onConfirm={note => { onReject(f, note); setRejecting(false) }} />}
      {zoomed && <ImageZoomModal path={thumbPath} onClose={() => setZoomed(false)} />}
    </div>
  )
}

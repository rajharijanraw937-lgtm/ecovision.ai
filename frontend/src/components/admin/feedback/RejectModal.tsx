import { useState } from 'react'
import { Modal, Btn, field } from '../ui'

/** Rejecting a correction requires a short note explaining why, shown to the user. */
export function RejectModal({ onClose, onConfirm, busy }: { onClose: () => void; onConfirm: (note: string) => void; busy: boolean }) {
  const [note, setNote] = useState('')
  return (
    <Modal title="Reject correction" onClose={onClose}>
      <div className="space-y-3">
        <label className="text-sm text-slate-700">
          Reason (shown to the user, required)
          <textarea value={note} onChange={e => setNote(e.target.value)} maxLength={500} rows={3} className={`${field} mt-1`} placeholder="e.g. The item in the photo is clearly plastic, not rubber." />
        </label>
        <p className="text-xs text-slate-400 text-right">{note.length}/500</p>
        <div className="flex justify-end gap-2">
          <Btn tone="ghost" onClick={onClose}>Cancel</Btn>
          <Btn tone="danger" disabled={!note.trim() || busy} onClick={() => onConfirm(note.trim())}>{busy ? 'Rejecting…' : 'Reject'}</Btn>
        </div>
      </div>
    </Modal>
  )
}

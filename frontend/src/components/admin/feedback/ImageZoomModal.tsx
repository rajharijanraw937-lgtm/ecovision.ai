import { useEffect, useState } from 'react'
import { Modal } from '../ui'
import api from '../../../services/api'

/** Enlarged view of a prediction image, opened by clicking its thumbnail. */
export function ImageZoomModal({ path, onClose }: { path: string; onClose: () => void }) {
  const [url, setUrl] = useState<string | null>(null)

  useEffect(() => {
    let objectUrl: string | null = null
    api.get(path, { responseType: 'blob' }).then(r => { objectUrl = URL.createObjectURL(r.data); setUrl(objectUrl) }).catch(() => {})
    return () => { if (objectUrl) URL.revokeObjectURL(objectUrl) }
  }, [path])

  return (
    <Modal title="Reported image" onClose={onClose} wide>
      {url ? <img src={url} alt="Reported waste item" className="max-h-[70vh] w-full object-contain rounded-lg" /> : <p className="text-sm text-slate-400">Loading…</p>}
    </Modal>
  )
}

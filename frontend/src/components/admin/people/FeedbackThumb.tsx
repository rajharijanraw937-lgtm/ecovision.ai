import { useEffect, useState } from 'react'
import api from '../../../services/api'

/** Unlike Thumb, this renders nothing at all if the image 404s (prediction image may have been removed). */
export function FeedbackThumb({ path }: { path: string }) {
  const [url, setUrl] = useState<string | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    let objectUrl: string | null = null
    api.get(path, { responseType: 'blob' })
      .then(r => { objectUrl = URL.createObjectURL(r.data); setUrl(objectUrl) })
      .catch(() => setFailed(true))
    return () => { if (objectUrl) URL.revokeObjectURL(objectUrl) }
  }, [path])

  if (failed) return null
  if (!url) return <div className="w-12 h-12 rounded-lg bg-slate-100 animate-pulse shrink-0" />
  return <img src={url} alt="" className="w-12 h-12 rounded-lg object-cover border border-slate-200 shrink-0" />
}

import { useEffect, useState } from 'react'
import api from '../services/api'

/** <img src> and window.open can't send the JWT, so fetch protected files as blobs. */
export function useAuthImage(path: string | null) {
  const [url, setUrl] = useState<string | null>(null)
  useEffect(() => {
    if (!path) return
    let objectUrl: string | null = null
    api.get(path, { responseType: 'blob' }).then(r => { objectUrl = URL.createObjectURL(r.data); setUrl(objectUrl) }).catch(() => setUrl(null))
    return () => { if (objectUrl) URL.revokeObjectURL(objectUrl) }
  }, [path])
  return url
}

export async function downloadAuthFile(path: string, filename: string) {
  const r = await api.get(path, { responseType: 'blob' })
  const url = URL.createObjectURL(r.data)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

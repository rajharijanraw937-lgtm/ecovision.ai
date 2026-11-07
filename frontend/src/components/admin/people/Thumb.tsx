import { ImageOff } from 'lucide-react'
import { useAuthImage } from '../../../utils/authFiles'

export function Thumb({ path, size = 48 }: { path: string | null; size?: number }) {
  const url = useAuthImage(path)
  if (!path) return <div style={{ width: size, height: size }} className="rounded-lg bg-slate-100 flex items-center justify-center text-slate-400"><ImageOff size={16} /></div>
  return url
    ? <img src={url} alt="" style={{ width: size, height: size }} className="rounded-lg object-cover border border-slate-200" />
    : <div style={{ width: size, height: size }} className="rounded-lg bg-slate-100 animate-pulse" />
}

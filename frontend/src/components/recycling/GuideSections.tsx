import { CheckCircle2, XCircle, AlertTriangle } from 'lucide-react'

export function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="mb-5">
      <h3 className="text-sm font-semibold text-gray-800 uppercase tracking-wide mb-2 border-b border-gray-100 pb-1">{title}</h3>
      {children}
    </div>
  )
}

export function Chips({ items, tone = 'green' }: { items?: string[] | null; tone?: 'green' | 'gray' }) {
  if (!items?.length) return null
  const cls = tone === 'green' ? 'bg-green-50 text-green-700' : 'bg-gray-100 text-gray-700'
  return <div className="flex flex-wrap gap-2">{items.map(i => <span key={i} className={`badge ${cls}`}>{i}</span>)}</div>
}

export function Checklist({ items, ok }: { items?: string[] | null; ok: boolean }) {
  if (!items?.length) return null
  const Icon = ok ? CheckCircle2 : XCircle
  return (
    <ul className="space-y-1">
      {items.map(i => <li key={i} className="text-sm text-gray-700 flex gap-2"><Icon size={16} className={`flex-shrink-0 mt-0.5 ${ok ? 'text-green-600' : 'text-red-500'}`} />{i}</li>)}
    </ul>
  )
}

export function Steps({ items }: { items?: string[] | null }) {
  if (!items?.length) return null
  return (
    <ol className="space-y-2">
      {items.map((s, i) => <li key={s} className="flex gap-3 text-sm"><span className="flex-shrink-0 w-6 h-6 rounded-full bg-green-100 text-green-700 flex items-center justify-center text-xs font-bold">{i + 1}</span>{s}</li>)}
    </ol>
  )
}

export function Mistakes({ items }: { items?: string[] | null }) {
  if (!items?.length) return null
  return (
    <ul className="space-y-1">
      {items.map(m => <li key={m} className="text-sm text-gray-700 flex gap-2"><AlertTriangle size={15} className="flex-shrink-0 mt-0.5 text-orange-500" />{m}</li>)}
    </ul>
  )
}

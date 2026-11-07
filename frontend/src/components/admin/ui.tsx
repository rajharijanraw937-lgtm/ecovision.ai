/* Admin console UI kit: slate + green look, matching the user app. */
import { ReactNode, useEffect, useState } from 'react'
import { X, LucideIcon } from 'lucide-react'

export const errText = (e: unknown, fallback: string) =>
  (e as { response?: { data?: { message?: string } } })?.response?.data?.message || fallback

export function Panel({ title, action, children, className = '' }: { title?: ReactNode; action?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`bg-white rounded-2xl border border-slate-200 shadow-sm ${className}`}>
      {(title || action) && <header className="flex items-center justify-between gap-3 px-5 py-3 border-b border-slate-100"><h3 className="font-semibold text-slate-800">{title}</h3>{action}</header>}
      <div className="p-5">{children}</div>
    </section>
  )
}

export function Kpi({ label, value, icon: Icon, tone = 'green', hint }: { label: string; value: ReactNode; icon: LucideIcon; tone?: 'green' | 'emerald' | 'amber' | 'rose' | 'sky' | 'slate'; hint?: string }) {
  const tones = { green: 'bg-green-50 text-green-600', emerald: 'bg-emerald-50 text-emerald-600', amber: 'bg-amber-50 text-amber-600', rose: 'bg-rose-50 text-rose-600', sky: 'bg-sky-50 text-sky-600', slate: 'bg-slate-100 text-slate-600' }
  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-4 flex items-center gap-3 shadow-sm">
      <div className={`p-2.5 rounded-xl ${tones[tone]}`}><Icon size={20} /></div>
      <div className="min-w-0"><p className="text-xs uppercase tracking-wide text-slate-500">{label}</p><p className="text-2xl font-bold text-slate-900 leading-tight">{value}</p>{hint && <p className="text-xs text-slate-400">{hint}</p>}</div>
    </div>
  )
}

export function Tag({ children, tone = 'slate' }: { children: ReactNode; tone?: 'slate' | 'green' | 'emerald' | 'amber' | 'rose' }) {
  const tones = { slate: 'bg-slate-100 text-slate-700', green: 'bg-green-100 text-green-700', emerald: 'bg-emerald-100 text-emerald-700', amber: 'bg-amber-100 text-amber-800', rose: 'bg-rose-100 text-rose-700' }
  return <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium ${tones[tone]}`}>{children}</span>
}

type BtnTone = 'primary' | 'ghost' | 'danger' | 'success'
export function Btn({ tone = 'primary', className = '', ...p }: React.ButtonHTMLAttributes<HTMLButtonElement> & { tone?: BtnTone }) {
  const tones = { primary: 'bg-green-600 hover:bg-green-700 text-white', ghost: 'bg-white hover:bg-slate-50 text-slate-700 border border-slate-300', danger: 'bg-rose-600 hover:bg-rose-700 text-white', success: 'bg-emerald-600 hover:bg-emerald-700 text-white' }
  return <button {...p} className={`inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition disabled:opacity-50 disabled:cursor-not-allowed ${tones[tone]} ${className}`} />
}

export const field = 'w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-500'

export function Modal({ title, onClose, children, wide }: { title: string; onClose: () => void; children: ReactNode; wide?: boolean }) {
  useEscape(onClose)
  return (
    <div className="fixed inset-0 z-50 bg-slate-900/60 flex items-start justify-center p-4 overflow-y-auto" onClick={onClose}>
      <div className={`bg-white rounded-2xl shadow-2xl w-full ${wide ? 'max-w-3xl' : 'max-w-lg'} my-8`} onClick={e => e.stopPropagation()} role="dialog" aria-label={title}>
        <header className="flex items-center justify-between px-5 py-3 border-b border-slate-100"><h3 className="font-semibold text-slate-900">{title}</h3><button onClick={onClose} aria-label="Close"><X size={18} className="text-slate-500" /></button></header>
        <div className="p-5">{children}</div>
      </div>
    </div>
  )
}

export function Notice({ msg }: { msg: { ok: boolean; t: string } | null }) {
  if (!msg) return null
  return <div role="status" className={`rounded-lg px-4 py-2.5 text-sm mb-4 ${msg.ok ? 'bg-emerald-50 text-emerald-800 border border-emerald-200' : 'bg-rose-50 text-rose-800 border border-rose-200'}`}>{msg.t}</div>
}

export function useNotice() {
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)
  return { msg, ok: (t: string) => setMsg({ ok: true, t }), fail: (t: string) => setMsg({ ok: false, t }), clear: () => setMsg(null) }
}

export function Pager({ page, pages, onPage }: { page: number; pages: number; onPage: (p: number) => void }) {
  if (pages <= 1) return null
  return (
    <div className="flex items-center justify-end gap-2 pt-4 text-sm">
      <Btn tone="ghost" disabled={page <= 1} onClick={() => onPage(page - 1)}>Previous</Btn>
      <span className="text-slate-500">Page {page} of {pages}</span>
      <Btn tone="ghost" disabled={page >= pages} onClick={() => onPage(page + 1)}>Next</Btn>
    </div>
  )
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="text-sm text-slate-500 text-center py-10">{children}</p>
}

export function PageTitle({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-3 mb-6">
      <div><h1 className="text-2xl font-bold text-slate-900">{title}</h1>{subtitle && <p className="text-sm text-slate-500 mt-0.5">{subtitle}</p>}</div>{action}
    </div>
  )
}

export function useEscape(onClose: () => void) {
  useEffect(() => {
    const h = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [onClose])
}

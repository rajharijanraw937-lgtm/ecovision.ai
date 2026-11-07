import { useEffect, useState } from 'react'
import api from '../services/api'
import { useNavigate } from 'react-router-dom'
import { Search, XCircle, CheckCircle2, ArrowRight } from 'lucide-react'
import PageHeader from '../components/shared/PageHeader'
import { MISTAKES } from '../components/recycling/mistakesData'

export default function RecyclingMistakes() {
  const [q, setQ] = useState('')
  const navigate = useNavigate()
  const [items, setItems] = useState<{ item: string; category: string; category_display: string; note: string }[]>([])
  const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean)
  useEffect(() => {
    if (!words.length) { setItems([]); return }
    const t = setTimeout(() => api.get('/recycling/search', { params: { q: q.trim() } }).then(r => setItems(r.data.data)).catch(() => setItems([])), 250)
    return () => clearTimeout(t)
  }, [q])  // eslint-disable-line react-hooks/exhaustive-deps
  const itemCats = new Set(items.map(i => i.category))
  const list = MISTAKES.filter(m => {
    const text = `${m.title} ${m.problem} ${m.category} ${m.correct.join(' ')}`.toLowerCase()
    return !words.length || words.every(w => text.includes(w)) || itemCats.has(m.category)
  })

  return (
    <div>
      <PageHeader title="Common Recycling Mistakes" subtitle="Small habits that stop recyclables from being recycled — and what to do instead" />
      <div className="relative max-w-md mb-6">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
        <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search mistakes (e.g. pizza, battery, bag)..." className="input-field pl-9" />
      </div>
      {items.length > 0 && <div className="card mb-6" aria-label="How to dispose">
        <h3 className="font-semibold text-gray-900 mb-2">How to dispose of “{q.trim()}”</h3>
        <ul className="space-y-2">{items.map(i => (
          <li key={i.item + i.category} className="text-sm flex flex-wrap items-baseline gap-2">
            <span className="font-medium capitalize">{i.item}</span>
            <button onClick={() => navigate(`/dashboard/recycling?category=${i.category}`)} className="text-xs bg-green-50 text-green-700 rounded-full px-2 py-0.5 hover:underline">{i.category_display}</button>
            <span className="text-gray-600">{i.note}</span></li>))}</ul>
      </div>}
      {list.length === 0 && items.length === 0 && <div className="card text-center text-gray-500 py-10">Nothing found for "{q}". Try another word (e.g. bottle, tyre, phone) or open the <button onClick={() => navigate('/dashboard/recycling')} className="text-green-700 underline">Recycling Guide</button>.</div>}
      <div className="grid gap-4 md:grid-cols-2">
        {list.map(m => (
          <div key={m.id} className="card flex flex-col">
            <div className="flex items-start gap-3 mb-3">
              <span className="text-3xl" aria-hidden>{m.emoji}</span>
              <h3 className="font-semibold text-gray-900">{m.title}</h3>
            </div>
            <div className="bg-red-50 border border-red-100 rounded-lg p-3 mb-3">
              <p className="text-xs font-semibold text-red-700 uppercase mb-1 flex items-center gap-1"><XCircle size={13} /> Why it's a problem</p>
              <p className="text-sm text-red-900">{m.problem}</p>
            </div>
            <div className="bg-green-50 border border-green-100 rounded-lg p-3 mb-3 flex-1">
              <p className="text-xs font-semibold text-green-700 uppercase mb-1 flex items-center gap-1"><CheckCircle2 size={13} /> Do this instead</p>
              <ol className="text-sm text-green-900 space-y-1 list-decimal list-inside">{m.correct.map(s => <li key={s}>{s}</li>)}</ol>
            </div>
            <button onClick={() => navigate(`/dashboard/recycling?category=${m.category}`)} className="text-sm text-green-700 font-semibold hover:underline flex items-center gap-1 self-start">
              Full recycling guide <ArrowRight size={14} />
            </button>
          </div>
        ))}
      </div>
      <p className="text-xs text-gray-400 mt-6">General guidance. Rules differ between cities — check your local municipal guidelines.</p>
    </div>
  )
}

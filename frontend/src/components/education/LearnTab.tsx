import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Lightbulb, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react'
import api from '../../services/api'
import { TOPICS } from './learnData'

export default function LearnTab() {
  const [tip, setTip] = useState('')
  const [open, setOpen] = useState<string | null>(TOPICS[0].id)
  useEffect(() => { api.get('/insights/dashboard').then(r => setTip(r.data.data.tip)).catch(() => {}) }, [])

  return (
    <div className="space-y-4 max-w-4xl">
      <div className="grid md:grid-cols-2 gap-4">
        {tip && <div className="card bg-gradient-to-br from-green-700 to-emerald-600 text-white"><p className="text-xs uppercase font-semibold opacity-80 flex items-center gap-1"><Lightbulb size={14} />Today's eco tip</p><p className="mt-2 font-medium">{tip}</p></div>}
        <Link to="/dashboard/mistakes" className="card hover:shadow-md flex items-start gap-3">
          <AlertTriangle className="text-orange-500 flex-shrink-0" />
          <div><p className="font-semibold text-gray-900">Common recycling mistakes</p><p className="text-sm text-gray-500">Greasy boxes, batteries in bins, wish-cycling — and what to do instead →</p></div>
        </Link>
      </div>
      {TOPICS.map(t => (
        <div key={t.id} className="card">
          <button onClick={() => setOpen(open === t.id ? null : t.id)} className="w-full flex items-center justify-between text-left">
            <span className="font-semibold text-gray-900 flex items-center gap-3"><span className="text-2xl" aria-hidden>{t.emoji}</span>{t.title}</span>
            {open === t.id ? <ChevronUp size={18} className="text-gray-500" /> : <ChevronDown size={18} className="text-gray-500" />}
          </button>
          {open === t.id && (
            <div className="mt-3">
              <p className="text-sm text-gray-600 mb-3">{t.intro}</p>
              <ol className="space-y-2">{t.steps.map((s, i) => <li key={s} className="flex gap-3 text-sm"><span className="flex-shrink-0 w-6 h-6 rounded-full bg-green-100 text-green-700 flex items-center justify-center text-xs font-bold">{i + 1}</span>{s}</li>)}</ol>
              {t.note && <p className="text-xs text-gray-400 mt-3">{t.note}</p>}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

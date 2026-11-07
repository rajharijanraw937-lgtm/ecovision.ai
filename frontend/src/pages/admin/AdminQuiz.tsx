import { useEffect, useState } from 'react'
import { Plus, Pencil, Trash2, Check } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Panel, Btn, Tag, Notice, useNotice, Empty, errText } from '../../components/admin/ui.tsx'
import QuizModal from '../../components/admin/content/QuizModal.tsx'
import { QuizQuestion } from '../../components/admin/content/types'

const diffTone = (d: string) => (d === 'easy' ? 'emerald' : d === 'hard' ? 'rose' : 'amber') as 'emerald' | 'rose' | 'amber'

export default function AdminQuiz() {
  const [questions, setQuestions] = useState<QuizQuestion[]>([])
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState<QuizQuestion | null>(null)
  const [adding, setAdding] = useState(false)
  const notice = useNotice()

  const load = () => {
    setLoading(true)
    api.get('/admin/quiz').then(r => setQuestions(r.data.data || [])).catch(() => notice.fail('Could not load quiz questions')).finally(() => setLoading(false))
  }
  useEffect(load, [])

  const remove = async (q: QuizQuestion) => {
    if (!confirm('Delete this question? It will no longer appear in the quiz.')) return
    try {
      await api.delete(`/admin/quiz/${q.id}`)
      notice.ok('Question deleted')
      load()
    } catch (e) { notice.fail(errText(e, 'Delete failed')) }
  }

  return (
    <div>
      <PageTitle title="Quiz" subtitle="Users get the first 10 questions"
        action={<Btn onClick={() => setAdding(true)}><Plus size={16} /> Add question</Btn>} />
      <Notice msg={notice.msg} />
      <Panel>
        {loading ? <Empty>Loading…</Empty> : questions.length === 0 ? <Empty>No quiz questions yet.</Empty> : (
          <div className="space-y-4">
            {questions.map((q, i) => (
              <div key={q.id} className="border border-slate-200 rounded-xl p-4">
                <div className="flex items-start justify-between gap-3">
                  <p className="font-medium text-slate-900"><span className="text-slate-400 mr-2">{i + 1}.</span>{q.question}</p>
                  <div className="flex items-center gap-2 shrink-0">
                    <Btn tone="ghost" onClick={() => setEditing(q)} aria-label="Edit" title="Edit question"><Pencil size={14} /></Btn>
                    <Btn tone="danger" onClick={() => remove(q)} aria-label="Delete" title="Delete question"><Trash2 size={14} /></Btn>
                  </div>
                </div>
                <div className="flex gap-2 mt-2">
                  <Tag tone={diffTone(q.difficulty)}>{q.difficulty}</Tag>
                  <Tag tone="green">{q.category}</Tag>
                </div>
                <ul className="mt-3 grid sm:grid-cols-2 gap-2">
                  {q.options.map((o, idx) => (
                    <li key={idx} className={`text-sm px-3 py-1.5 rounded-lg border flex items-center gap-2 ${idx === q.correct_index ? 'bg-emerald-50 border-emerald-300 text-emerald-800' : 'border-slate-200 text-slate-600'}`}>
                      {idx === q.correct_index && <Check size={14} />}{o}
                    </li>
                  ))}
                </ul>
                {q.explanation && <p className="text-xs text-slate-400 mt-2">{q.explanation}</p>}
              </div>
            ))}
          </div>
        )}
      </Panel>

      {adding && <QuizModal q={null} onClose={() => setAdding(false)} onSaved={() => { setAdding(false); load(); notice.ok('Question added') }} onError={notice.fail} />}
      {editing && <QuizModal q={editing} onClose={() => setEditing(null)} onSaved={() => { setEditing(null); load(); notice.ok('Question updated') }} onError={notice.fail} />}
    </div>
  )
}

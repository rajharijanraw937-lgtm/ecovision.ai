import { useState } from 'react'
import { Plus, Trash2 } from 'lucide-react'
import { Modal, Btn, field, errText } from '../ui.tsx'
import api from '../../../services/api'
import { QuizQuestion, QUIZ_CATEGORIES } from './types'

export default function QuizModal({ q, onClose, onSaved, onError }: { q: QuizQuestion | null; onClose: () => void; onSaved: () => void; onError: (m: string) => void }) {
  const [question, setQuestion] = useState(q?.question || '')
  const [options, setOptions] = useState<string[]>(q?.options?.length ? [...q.options] : ['', ''])
  const [correct, setCorrect] = useState(q?.correct_index ?? 0)
  const [explanation, setExplanation] = useState(q?.explanation || '')
  const [category, setCategory] = useState(q?.category || QUIZ_CATEGORIES[0])
  const [difficulty, setDifficulty] = useState<'easy' | 'medium' | 'hard'>(q?.difficulty || 'medium')
  const [saving, setSaving] = useState(false)

  const setOpt = (i: number, v: string) => setOptions(options.map((o, idx) => (idx === i ? v : o)))
  const addOpt = () => options.length < 6 && setOptions([...options, ''])
  const removeOpt = (i: number) => {
    if (options.length <= 2) return
    setOptions(options.filter((_, idx) => idx !== i))
    if (correct >= i && correct > 0) setCorrect(correct - 1)
  }

  const submit = async () => {
    const cleaned = options.map(o => o.trim()).filter(Boolean)
    if (!question.trim() || cleaned.length < 2) return onError('A question and at least 2 options are required')
    setSaving(true)
    const payload = { question: question.trim(), options: cleaned, correct_index: correct, explanation, category, difficulty }
    try {
      if (q) await api.put(`/admin/quiz/${q.id}`, payload)
      else await api.post('/admin/quiz', payload)
      onSaved()
    } catch (e) { onError(errText(e, 'Save failed')) } finally { setSaving(false) }
  }

  return (
    <Modal title={q ? 'Edit question' : 'Add question'} onClose={onClose} wide>
      <div className="space-y-3">
        <label className="block text-sm font-medium text-slate-700">Question<textarea className={field} rows={2} value={question} onChange={e => setQuestion(e.target.value)} /></label>

        <div>
          <p className="text-sm font-medium text-slate-700 mb-1">Options (select the correct one)</p>
          <div className="space-y-2">
            {options.map((o, i) => (
              <div key={i} className="flex items-center gap-2">
                <input type="radio" name="correct" checked={correct === i} onChange={() => setCorrect(i)} />
                <input className={field} value={o} onChange={e => setOpt(i, e.target.value)} placeholder={`Option ${i + 1}`} />
                <Btn tone="ghost" disabled={options.length <= 2} onClick={() => removeOpt(i)} aria-label={`Remove option ${i + 1}`}><Trash2 size={14} /></Btn>
              </div>
            ))}
          </div>
          <Btn tone="ghost" className="mt-2" disabled={options.length >= 6} onClick={addOpt}><Plus size={14} /> Add option</Btn>
        </div>

        <label className="block text-sm font-medium text-slate-700">Explanation<textarea className={field} rows={2} value={explanation} onChange={e => setExplanation(e.target.value)} /></label>

        <div className="grid grid-cols-2 gap-3">
          <label className="block text-sm font-medium text-slate-700">Category
            <select className={field} value={category} onChange={e => setCategory(e.target.value)}>
              {QUIZ_CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
          </label>
          <label className="block text-sm font-medium text-slate-700">Difficulty
            <select className={field} value={difficulty} onChange={e => setDifficulty(e.target.value as 'easy' | 'medium' | 'hard')}>
              <option value="easy">Easy</option><option value="medium">Medium</option><option value="hard">Hard</option>
            </select>
          </label>
        </div>
      </div>
      <div className="flex justify-end gap-2 pt-4 mt-2 border-t border-slate-100">
        <Btn tone="ghost" onClick={onClose} disabled={saving}>Cancel</Btn>
        <Btn tone="primary" onClick={submit} disabled={saving}>{saving ? 'Saving…' : 'Save'}</Btn>
      </div>
    </Modal>
  )
}

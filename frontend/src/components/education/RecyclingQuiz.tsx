import { useEffect, useState } from 'react'
import { CheckCircle, XCircle, Trophy, History } from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../shared/LoadingSpinner'

interface Q { id: number; question: string; options: string[] }
interface Review extends Q { chosen: number | null; correct_index: number; explanation: string }
interface Result { attempt: { score: number; total_questions: number; percentage: number }; points_awarded: number; points_note: string | null; review: Review[] }
interface Attempt { id: number; score: number; total_questions: number; percentage: number; completed_at: string }

export default function RecyclingQuiz() {
  const [qs, setQs] = useState<Q[]>([])
  const [answers, setAnswers] = useState<Record<number, number>>({})
  const [result, setResult] = useState<Result | null>(null)
  const [history, setHistory] = useState<Attempt[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const loadHistory = () => api.get('/rewards/quiz-history').then(r => setHistory(r.data.data)).catch(() => {})
  useEffect(() => {
    api.get('/rewards/quiz-questions').then(r => setQs(r.data.data)).catch(() => setError('Could not load quiz questions.')).finally(() => setLoading(false))
    loadHistory()
  }, [])

  const submit = async () => {
    setBusy(true); setError('')
    try { const r = await api.post('/rewards/quiz-attempt', { answers }); setResult(r.data.data); loadHistory() }
    catch (e) { setError((e as { response?: { data?: { message?: string } } })?.response?.data?.message || 'Could not submit quiz.') } finally { setBusy(false) }
  }
  const restart = () => { setAnswers({}); setResult(null) }

  if (loading) return <div className="flex justify-center py-8"><LoadingSpinner /></div>
  if (!qs.length) return <div className="card text-gray-500">{error || 'No quiz questions available yet.'}</div>

  return (
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-4">
        {result && (
          <div className="card text-center bg-green-50 border-green-200">
            <Trophy size={40} className="mx-auto text-yellow-500 mb-2" />
            <p className="text-3xl font-bold text-green-700">{result.attempt.score}/{result.attempt.total_questions}</p>
            <p className="text-sm text-gray-600">{result.attempt.percentage}% correct · {result.points_awarded > 0 ? `+${result.points_awarded} points` : 'no points'}</p>
            {result.points_note && <p className="text-xs text-gray-500 mt-1">{result.points_note}</p>}
            <button onClick={restart} className="btn-primary mx-auto mt-3">Try again</button>
          </div>
        )}
        {(result ? result.review : qs).map((q, idx) => {
          const r = result ? (q as Review) : null
          return (
            <div key={q.id} className="card">
              <p className="font-semibold text-gray-900 mb-3">{idx + 1}. {q.question}</p>
              <div className="space-y-2">
                {q.options.map((opt, i) => {
                  const picked = (r ? r.chosen : answers[q.id]) === i
                  let cls = 'w-full text-left px-4 py-2.5 rounded-lg border text-sm flex items-center gap-2 '
                  if (r) cls += i === r.correct_index ? 'bg-green-50 border-green-500 text-green-800' : picked ? 'bg-red-50 border-red-500 text-red-800' : 'border-gray-200 text-gray-500'
                  else cls += picked ? 'bg-green-50 border-green-600' : 'border-gray-200 hover:bg-gray-50'
                  return (
                    <button key={i} disabled={!!r} onClick={() => setAnswers({ ...answers, [q.id]: i })} className={cls}>
                      {r && i === r.correct_index && <CheckCircle size={15} className="text-green-600" />}
                      {r && picked && i !== r.correct_index && <XCircle size={15} className="text-red-600" />}
                      {opt}
                    </button>
                  )
                })}
              </div>
              {r?.explanation && <p className="text-sm text-blue-800 bg-blue-50 rounded-lg p-3 mt-3">{r.explanation}</p>}
            </div>
          )
        })}
        {!result && <>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button onClick={submit} disabled={busy || Object.keys(answers).length < qs.length} className="btn-primary">{busy ? 'Scoring...' : `Submit answers (${Object.keys(answers).length}/${qs.length})`}</button>
        </>}
      </div>
      <div className="card h-fit">
        <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2"><History size={16} />Your quiz history</h3>
        {history.length === 0 ? <p className="text-sm text-gray-500">No attempts yet.</p> : (
          <ul className="divide-y divide-gray-100">{history.map(a => <li key={a.id} className="py-2 flex justify-between text-sm"><span>{new Date(a.completed_at).toLocaleString()}</span><span className="font-semibold">{a.score}/{a.total_questions}</span></li>)}</ul>
        )}
        <p className="text-xs text-gray-400 mt-3">Answers are scored on the server. Quiz points are awarded once per day.</p>
      </div>
    </div>
  )
}

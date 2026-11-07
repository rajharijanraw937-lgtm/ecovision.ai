import { useState } from 'react'
import { Heart, MessageCircle, Trash2, MapPin } from 'lucide-react'
import api from '../../services/api'
import ReportButton from './ReportButton'
import { Post, Comment, errMsg } from './types'

const TYPE_STYLE: Record<string, string> = { tip: 'bg-green-100 text-green-700', achievement: 'bg-yellow-100 text-yellow-800', general: 'bg-gray-100 text-gray-600' }

export default function PostCard({ post, onDeleted }: { post: Post; onDeleted: (id: number) => void }) {
  const [p, setP] = useState(post)
  const [comments, setComments] = useState<Comment[] | null>(null)
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const like = async () => {
    try { const r = await api.post(`/community/posts/${p.id}/like`); setP({ ...p, liked_by_me: r.data.data.liked, like_count: r.data.data.like_count }) }
    catch (e) { setError(errMsg(e, 'Could not like post.')) }
  }
  const toggleComments = async () => {
    if (comments) { setComments(null); return }
    try { const r = await api.get(`/community/posts/${p.id}/comments`); setComments(r.data.data.items || r.data.data) }
    catch (e) { setError(errMsg(e, 'Could not load comments.')) }
  }
  const addComment = async () => {
    if (!text.trim()) return
    setBusy(true); setError('')
    try { const r = await api.post(`/community/posts/${p.id}/comments`, { body: text.trim() }); setComments(c => [...(c || []), r.data.data]); setText(''); setP({ ...p, comment_count: p.comment_count + 1 }) }
    catch (e) { setError(errMsg(e, 'Could not add comment.')) } finally { setBusy(false) }
  }
  const delComment = async (id: number) => {
    if (!confirm('Delete this comment?')) return
    try { await api.delete(`/community/comments/${id}`); setComments(c => (c || []).filter(x => x.id !== id)); setP({ ...p, comment_count: Math.max(0, p.comment_count - 1) }) }
    catch (e) { setError(errMsg(e, 'Could not delete comment.')) }
  }
  const delPost = async () => {
    if (!confirm('Delete this post?')) return
    try { await api.delete(`/community/posts/${p.id}`); onDeleted(p.id) } catch (e) { setError(errMsg(e, 'Could not delete post.')) }
  }

  return (
    <div className="card">
      <div className="flex items-center gap-2 mb-1 flex-wrap">
        <span className={`badge ${TYPE_STYLE[p.type]}`}>{p.type}</span>
        <span className="text-sm font-medium text-gray-800">{p.author}</span>
        {p.city && <span className="text-xs text-gray-400 flex items-center gap-0.5"><MapPin size={11} />{p.city}</span>}
        <span className="text-xs text-gray-400 ml-auto">{new Date(p.created_at).toLocaleDateString()}</span>
        {p.status !== 'visible' && <span className="badge bg-red-100 text-red-700">{p.status}</span>}
      </div>
      <h3 className="font-semibold text-gray-900">{p.title}</h3>
      <p className="text-sm text-gray-700 whitespace-pre-line mt-1">{p.body}</p>
      <div className="flex items-center gap-4 mt-3 text-sm">
        <button onClick={like} className={`flex items-center gap-1 ${p.liked_by_me ? 'text-red-500' : 'text-gray-500 hover:text-red-500'}`}><Heart size={15} fill={p.liked_by_me ? 'currentColor' : 'none'} />{p.like_count}</button>
        <button onClick={toggleComments} className="flex items-center gap-1 text-gray-500 hover:text-green-700"><MessageCircle size={15} />{p.comment_count}</button>
        {p.is_mine ? <button onClick={delPost} className="text-gray-400 hover:text-red-600 flex items-center gap-1 text-xs"><Trash2 size={13} />Delete</button> : <ReportButton itemType="post" itemId={p.id} />}
      </div>
      {error && <p className="text-xs text-red-600 mt-2">{error}</p>}
      {comments && (
        <div className="mt-3 border-t border-gray-100 pt-3 space-y-2">
          {comments.length === 0 && <p className="text-xs text-gray-400">No comments yet.</p>}
          {comments.map(c => (
            <div key={c.id} className="text-sm bg-gray-50 rounded-lg px-3 py-2">
              <span className="font-medium text-gray-800">{c.author}</span> <span className="text-gray-700">{c.body}</span>
              <div className="mt-1">{c.is_mine ? <button onClick={() => delComment(c.id)} className="text-xs text-gray-400 hover:text-red-600">Delete</button> : <ReportButton itemType="comment" itemId={c.id} />}</div>
            </div>
          ))}
          <div className="flex gap-2">
            <input value={text} onChange={e => setText(e.target.value)} maxLength={500} placeholder="Write a comment..." className="input-field text-sm py-1.5" onKeyDown={e => e.key === 'Enter' && addComment()} />
            <button onClick={addComment} disabled={busy || !text.trim()} className="btn-primary text-sm py-1.5">Post</button>
          </div>
        </div>
      )}
    </div>
  )
}

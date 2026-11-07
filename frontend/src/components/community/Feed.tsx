import { useEffect, useState } from 'react'
import { Search, Send } from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../shared/LoadingSpinner'
import PostCard from './PostCard'
import { Post, errMsg } from './types'

export default function Feed() {
  const [posts, setPosts] = useState<Post[]>([])
  const [loading, setLoading] = useState(true)
  const [type, setType] = useState('')
  const [q, setQ] = useState('')
  const [myCity, setMyCity] = useState(false)
  const [form, setForm] = useState({ type: 'tip', title: '', body: '', show_city: true })
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null)

  const load = () => {
    setLoading(true)
    const params = new URLSearchParams()
    if (type) params.set('type', type)
    if (q.trim()) params.set('q', q.trim())
    if (myCity) params.set('my_city', 'true')
    api.get(`/community/posts?${params}`).then(r => setPosts(r.data.data.items)).catch(() => setPosts([])).finally(() => setLoading(false))
  }
  useEffect(() => { const t = setTimeout(load, 300); return () => clearTimeout(t) }, [type, q, myCity])

  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setMsg(null)
    try { const r = await api.post('/community/posts', form); setPosts(p => [r.data.data, ...p]); setForm({ ...form, title: '', body: '' }); setMsg({ ok: true, text: 'Posted!' }) }
    catch (err) { setMsg({ ok: false, text: errMsg(err, 'Could not publish post.') }) } finally { setBusy(false) }
  }

  return (
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-4">
        <div className="flex flex-wrap gap-2 items-center">
          <div className="relative flex-1 min-w-48"><Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" /><input value={q} onChange={e => setQ(e.target.value)} placeholder="Search posts..." className="input-field pl-9" /></div>
          <select value={type} onChange={e => setType(e.target.value)} className="input-field w-40"><option value="">All types</option><option value="tip">Tips</option><option value="achievement">Achievements</option><option value="general">General</option></select>
          <label className="flex items-center gap-2 text-sm text-gray-600"><input type="checkbox" className="accent-green-700" checked={myCity} onChange={e => setMyCity(e.target.checked)} />My city</label>
        </div>
        {loading ? <div className="flex justify-center py-10"><LoadingSpinner /></div>
          : posts.length === 0 ? <div className="card text-center text-gray-500 py-10">No posts yet. Be the first to share a recycling tip!</div>
          : posts.map(p => <PostCard key={p.id} post={p} onDeleted={id => setPosts(ps => ps.filter(x => x.id !== id))} />)}
      </div>
      <form onSubmit={submit} className="card space-y-3 h-fit">
        <h3 className="font-semibold text-gray-900">Share with the community</h3>
        <select value={form.type} onChange={e => setForm({ ...form, type: e.target.value })} className="input-field"><option value="tip">Recycling tip</option><option value="achievement">Achievement</option><option value="general">General</option></select>
        <input value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} maxLength={120} placeholder="Title" className="input-field" required />
        <textarea value={form.body} onChange={e => setForm({ ...form, body: e.target.value })} maxLength={2000} rows={4} placeholder="Write your tip or achievement..." className="input-field" required />
        <label className="flex items-center gap-2 text-sm text-gray-600"><input type="checkbox" className="accent-green-700" checked={form.show_city} onChange={e => setForm({ ...form, show_city: e.target.checked })} />Show my city on this post</label>
        {msg && <p className={`text-sm ${msg.ok ? 'text-green-700' : 'text-red-600'}`}>{msg.text}</p>}
        <button type="submit" disabled={busy || !form.title.trim() || !form.body.trim()} className="btn-primary w-full justify-center"><Send size={15} />{busy ? 'Posting...' : 'Post'}</button>
        <p className="text-xs text-gray-400">Only your first name and last initial are shown. Be kind — posts can be reported and moderated.</p>
      </form>
    </div>
  )
}

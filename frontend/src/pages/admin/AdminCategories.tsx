import { Link } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { Plus, Trash2, Pencil } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Panel, Btn, Tag, Modal, Notice, useNotice, Empty, field, errText } from '../../components/admin/ui.tsx'
import CategoryEditModal from '../../components/admin/content/CategoryEditModal.tsx'
import { Category } from '../../components/admin/content/types'

export default function AdminCategories() {
  const [cats, setCats] = useState<Category[]>([])
  const [loading, setLoading] = useState(true)
  const [adding, setAdding] = useState(false)
  const [editing, setEditing] = useState<Category | null>(null)
  const notice = useNotice()

  const load = () => {
    setLoading(true)
    api.get('/admin/categories').then(r => setCats(r.data.data || [])).catch(() => notice.fail('Could not load categories')).finally(() => setLoading(false))
  }
  useEffect(load, [])

  const remove = async (c: Category) => {
    if (!confirm(`Delete "${c.display_name}"? Past predictions keep their label, but new scans will no longer map to this category.`)) return
    try {
      await api.delete(`/admin/categories/${c.id}`)
      notice.ok('Category deleted')
      load()
    } catch (e) { notice.fail(errText(e, 'Delete failed')) }
  }

  const save = async (id: number, payload: Record<string, unknown>) => {
    try {
      await api.put(`/admin/categories/${id}`, payload)
      notice.ok('Saved — users see the new guide immediately')
      setEditing(null)
      load()
    } catch (e) { notice.fail(errText(e, 'Save failed')) }
  }

  const countInfo = (c: Category) => {
    const g = c.guide
    if (!g) return 'No guide yet'
    return `${(g.preparation_steps || []).length} steps · ${(g.common_mistakes || []).length} mistakes`
  }

  return (
    <div>
      <PageTitle title="Categories" subtitle="Recycling categories and their user-facing guides"
        action={<div className="flex gap-2"><Link to="/admin/quiz" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium border border-slate-300 bg-white hover:bg-green-50 text-slate-700">Quiz questions</Link><Btn onClick={() => setAdding(true)}><Plus size={16} /> Add category</Btn></div>} />
      <Notice msg={notice.msg} />
      <Panel>
        {loading ? <Empty>Loading…</Empty> : cats.length === 0 ? <Empty>No categories yet.</Empty> : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {cats.map(c => (
              <div key={c.id} className="border border-slate-200 rounded-xl p-4 flex flex-col gap-2">
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-full inline-block" style={{ background: c.color_code || '#64748b' }} />
                  <h3 className="font-semibold text-slate-900 flex-1 truncate">{c.display_name}</h3>
                  <Tag tone={c.is_recyclable ? 'emerald' : 'amber'}>{c.is_recyclable ? 'Recyclable' : 'Not recyclable'}</Tag>
                </div>
                <p className="text-xs text-slate-400">{c.name}</p>
                <p className="text-sm text-slate-600 line-clamp-2">{c.description || 'No description'}</p>
                <p className="text-xs text-slate-400">{countInfo(c)}</p>
                <div className="flex items-center gap-2 mt-auto pt-2">
                  <Btn tone="ghost" onClick={() => setEditing(c)}><Pencil size={14} /> Edit</Btn>
                  <Btn tone="danger" onClick={() => remove(c)} aria-label="Delete" title="Delete category"><Trash2 size={14} /></Btn>
                </div>
              </div>
            ))}
          </div>
        )}
      </Panel>

      {adding && <AddCategoryModal onClose={() => setAdding(false)} onCreated={() => { setAdding(false); load(); notice.ok('Category created') }} onError={(m) => notice.fail(m)} />}
      {editing && <CategoryEditModal cat={editing} onClose={() => setEditing(null)} onSave={(p) => save(editing.id, p)} />}
    </div>
  )
}

function AddCategoryModal({ onClose, onCreated, onError }: { onClose: () => void; onCreated: () => void; onError: (m: string) => void }) {
  const [name, setName] = useState('')
  const [display_name, setDisplayName] = useState('')
  const [color_code, setColor] = useState('#64748b')
  const [description, setDescription] = useState('')
  const [saving, setSaving] = useState(false)

  const submit = async () => {
    if (!name.trim() || !display_name.trim()) return onError('Name and display name are required')
    setSaving(true)
    try {
      await api.post('/admin/categories', { name: name.trim(), display_name: display_name.trim(), color_code, description })
      onCreated()
    } catch (e) { onError(errText(e, 'Could not create category')) } finally { setSaving(false) }
  }

  return (
    <Modal title="Add category" onClose={onClose}>
      <div className="space-y-3">
        <label className="block text-sm font-medium text-slate-700">Internal name<input className={field} value={name} onChange={e => setName(e.target.value)} placeholder="e.g. plastic" /></label>
        <label className="block text-sm font-medium text-slate-700">Display name<input className={field} value={display_name} onChange={e => setDisplayName(e.target.value)} /></label>
        <label className="block text-sm font-medium text-slate-700">Colour<input type="color" value={color_code} onChange={e => setColor(e.target.value)} className="h-9 w-16 border border-slate-300 rounded" /></label>
        <label className="block text-sm font-medium text-slate-700">Description<textarea className={field} rows={3} value={description} onChange={e => setDescription(e.target.value)} /></label>
      </div>
      <div className="flex justify-end gap-2 pt-4">
        <Btn tone="ghost" onClick={onClose} disabled={saving}>Cancel</Btn>
        <Btn tone="primary" onClick={submit} disabled={saving}>{saving ? 'Creating…' : 'Create'}</Btn>
      </div>
    </Modal>
  )
}

import { useState } from 'react'
import { Modal, Btn, field } from '../ui.tsx'
import { Category } from './types'

const LIST_FIELDS: { key: keyof NonNullable<Category['guide']>; label: string }[] = [
  { key: 'items_included', label: 'What belongs here' },
  { key: 'can_recycle', label: 'Can be recycled' },
  { key: 'cannot_recycle', label: 'Cannot be recycled' },
  { key: 'preparation_steps', label: 'Preparation steps (in order)' },
  { key: 'what_to_avoid', label: 'What to avoid' },
  { key: 'common_mistakes', label: 'Common mistakes' },
  { key: 'disposal_locations', label: 'Where to dispose (places)' },
  { key: 'recycled_products', label: 'Recycled into' },
  { key: 'sources', label: 'Sources' },
]

const toLines = (v?: string[]) => (v || []).join('\n')
const toArr = (v: string) => v.split('\n').map(s => s.trim()).filter(Boolean)

export default function CategoryEditModal({ cat, onClose, onSave }: { cat: Category; onClose: () => void; onSave: (payload: Record<string, unknown>) => Promise<void> }) {
  const [tab, setTab] = useState<'basics' | 'instructions' | 'local'>('basics')
  const [saving, setSaving] = useState(false)
  const [display_name, setDisplayName] = useState(cat.display_name)
  const [description, setDescription] = useState(cat.description || '')
  const [color_code, setColor] = useState(cat.color_code || '#64748b')
  const [is_recyclable, setRecyclable] = useState(cat.is_recyclable)
  const g = cat.guide || {}
  const [material_type, setMaterial] = useState(g.material_type || '')
  const [where_to_recycle, setWhere] = useState(g.where_to_recycle || '')
  const [environmental_benefits, setBenefits] = useState(g.environmental_benefits || '')
  const [lists, setLists] = useState<Record<string, string>>(() => {
    const o: Record<string, string> = {}
    LIST_FIELDS.forEach(f => { o[f.key as string] = toLines(g[f.key] as string[] | undefined) })
    return o
  })
  const rn = g.region_notes || {}
  const [general, setGeneral] = useState(rn.general || '')
  const [IN, setIN] = useState(rn.IN || '')
  const [AU, setAU] = useState(rn.AU || '')

  const save = async () => {
    setSaving(true)
    const guide: Record<string, unknown> = { material_type, where_to_recycle, environmental_benefits, is_recyclable, region_notes: { general, IN, AU } }
    LIST_FIELDS.forEach(f => { guide[f.key as string] = toArr(lists[f.key as string]) })
    try {
      await onSave({ display_name, description, color_code, icon: cat.icon, is_recyclable, guide })
    } finally {
      setSaving(false)
    }
  }

  const tabs: { id: typeof tab; label: string }[] = [{ id: 'basics', label: 'Basics' }, { id: 'instructions', label: 'Instructions' }, { id: 'local', label: 'Local rules' }]

  return (
    <Modal title={`Edit ${cat.display_name}`} onClose={onClose} wide>
      <div className="flex gap-2 border-b border-slate-100 mb-4">
        {tabs.map(t => (
          <button key={t.id} onClick={() => setTab(t.id)} className={`px-3 py-2 text-sm font-medium border-b-2 -mb-px ${tab === t.id ? 'border-green-600 text-green-700' : 'border-transparent text-slate-500 hover:text-slate-700'}`}>{t.label}</button>
        ))}
      </div>

      {tab === 'basics' && (
        <div className="space-y-3">
          <label className="block text-sm font-medium text-slate-700">Display name<input className={field} value={display_name} onChange={e => setDisplayName(e.target.value)} /></label>
          <label className="block text-sm font-medium text-slate-700">Description<textarea className={field} rows={3} value={description} onChange={e => setDescription(e.target.value)} /></label>
          <label className="block text-sm font-medium text-slate-700">Colour<input type="color" value={color_code} onChange={e => setColor(e.target.value)} className="h-9 w-16 border border-slate-300 rounded" /></label>
          <label className="flex items-center gap-2 text-sm font-medium text-slate-700"><input type="checkbox" checked={is_recyclable} onChange={e => setRecyclable(e.target.checked)} /> Recyclable</label>
        </div>
      )}

      {tab === 'instructions' && (
        <div className="space-y-3 max-h-[55vh] overflow-y-auto pr-1">
          <label className="block text-sm font-medium text-slate-700">Material / title<input className={field} value={material_type} onChange={e => setMaterial(e.target.value)} /></label>
          {LIST_FIELDS.map(f => (
            <label key={f.key as string} className="block text-sm font-medium text-slate-700">{f.label} <span className="text-slate-400 text-xs">(one per line)</span>
              <textarea className={field} rows={3} value={lists[f.key as string]} onChange={e => setLists({ ...lists, [f.key as string]: e.target.value })} />
            </label>
          ))}
          <label className="block text-sm font-medium text-slate-700">Where to recycle (summary)<textarea className={field} rows={2} value={where_to_recycle} onChange={e => setWhere(e.target.value)} /></label>
          <label className="block text-sm font-medium text-slate-700">Environmental benefits<textarea className={field} rows={2} value={environmental_benefits} onChange={e => setBenefits(e.target.value)} /></label>
        </div>
      )}

      {tab === 'local' && (
        <div className="space-y-3">
          <label className="block text-sm font-medium text-slate-700">General<textarea className={field} rows={3} value={general} onChange={e => setGeneral(e.target.value)} /></label>
          <label className="block text-sm font-medium text-slate-700">India<textarea className={field} rows={3} value={IN} onChange={e => setIN(e.target.value)} /></label>
          <label className="block text-sm font-medium text-slate-700">Australia<textarea className={field} rows={3} value={AU} onChange={e => setAU(e.target.value)} /></label>
        </div>
      )}

      <div className="flex justify-end gap-2 pt-4 mt-2 border-t border-slate-100">
        <Btn tone="ghost" onClick={onClose} disabled={saving}>Cancel</Btn>
        <Btn tone="primary" onClick={save} disabled={saving}>{saving ? 'Saving…' : 'Save'}</Btn>
      </div>
    </Modal>
  )
}

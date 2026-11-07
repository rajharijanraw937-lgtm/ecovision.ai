import { useEscape } from './ui'
import { useState } from 'react'
import { X } from 'lucide-react'
import api from '../../services/api'
import { RecyclingCentre } from '../../types'

interface Props { centre: RecyclingCentre | null; onClose: () => void; onSaved: () => void }

export default function CentreFormModal({ centre, onClose, onSaved }: Props) {
  const [form, setForm] = useState({
    name: centre?.name || '', address: centre?.address || '', city: centre?.city || '',
    latitude: centre?.latitude?.toString() || '', longitude: centre?.longitude?.toString() || '',
    phone: centre?.phone || '', website: centre?.website || '',
    is_verified: centre ? centre.is_verified : true,  // an admin adding a centre vouches for it data_source: centre?.data_source || 'admin_entry',
    materials: centre?.materials.map(m => m.material_name).join(', ') || ''
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const save = async (e: React.FormEvent) => {
    e.preventDefault(); setSaving(true); setError('')
    const payload = {
      ...form, latitude: parseFloat(form.latitude), longitude: parseFloat(form.longitude),
      materials: form.materials.split(',').map(m => m.trim()).filter(Boolean)
    }
    try {
      if (centre) await api.put(`/admin/centres/${centre.id}`, payload)
      else await api.post('/admin/centres', payload)
      onSaved()
    } catch { setError('Failed to save. Check required fields.') } finally { setSaving(false) }
  }

  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement>) => setForm(f => ({ ...f, [k]: e.target.value }))

  useEscape(onClose)
  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg max-h-[90vh] overflow-y-auto" onClick={e => e.stopPropagation()} role="dialog" aria-label={centre ? "Edit centre" : "Add centre"}>
        <div className="flex items-center justify-between p-5 border-b border-gray-100">
          <h2 className="font-bold text-gray-900">{centre ? 'Edit Centre' : 'Add Recycling Centre'}</h2>
          <button onClick={onClose} aria-label="Close"><X size={20} className="text-gray-500" /></button>
        </div>
        <form onSubmit={save} className="p-5 space-y-3">
          {error && <div className="bg-red-50 text-red-700 rounded-lg p-3 text-sm">{error}</div>}
          {[['name', 'Centre Name'], ['address', 'Address'], ['city', 'City'], ['latitude', 'Latitude'], ['longitude', 'Longitude'], ['phone', 'Phone'], ['website', 'Website'], ['data_source', 'Data Source'], ['materials', 'Materials (comma-separated)']].map(([k, lbl]) => (
            <label key={k} className="block"><span className="label">{lbl}</span><input className="input-field" value={form[k as keyof typeof form] as string} onChange={set(k)} required={k === 'name'} /></label>
          ))}
          <div className="flex items-center gap-2"><input type="checkbox" id="verified" checked={form.is_verified} onChange={e => setForm(f => ({ ...f, is_verified: e.target.checked }))} /><label htmlFor="verified" className="text-sm font-medium">Mark as Verified</label></div>
          <div className="flex gap-3 pt-2">
            <button type="submit" disabled={saving} className="btn-primary">{saving ? 'Saving...' : 'Save Centre'}</button>
            <button type="button" onClick={onClose} className="btn-secondary">Cancel</button>
          </div>
        </form>
      </div>
    </div>
  )
}

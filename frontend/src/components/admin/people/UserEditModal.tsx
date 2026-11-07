import { useState } from 'react'
import { Modal, Btn, field, Notice, useNotice, errText } from '../ui'
import { AdminUser } from './types'
import api from '../../../services/api'

export function UserEditModal({ user, onClose, onSaved }: { user: AdminUser; onClose: () => void; onSaved: () => void }) {
  const [full_name, setFullName] = useState(user.profile?.full_name || '')
  const [email, setEmail] = useState(user.email)
  const [phone, setPhone] = useState(user.profile?.phone || '')
  const [city, setCity] = useState(user.profile?.city || '')
  const [role, setRole] = useState(user.role)
  const [is_active, setIsActive] = useState(user.is_active)
  const [saving, setSaving] = useState(false)
  const n = useNotice()

  const save = async () => {
    setSaving(true); n.clear()
    try {
      await api.put(`/admin/users-manage/${user.id}`, { full_name, email, phone, city, role, is_active })
      onSaved()
    } catch (e) {
      n.fail(errText(e, 'Could not save changes.'))
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal title="Edit user" onClose={onClose}>
      <Notice msg={n.msg} />
      <div className="space-y-3">
        <div>
          <label className="text-xs text-slate-500">Full name</label>
          <input className={field} value={full_name} onChange={e => setFullName(e.target.value)} />
        </div>
        <div>
          <label className="text-xs text-slate-500">Email</label>
          <input className={field} value={email} onChange={e => setEmail(e.target.value)} />
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="text-xs text-slate-500">Phone</label>
            <input className={field} value={phone} onChange={e => setPhone(e.target.value)} />
          </div>
          <div>
            <label className="text-xs text-slate-500">City</label>
            <input className={field} value={city} onChange={e => setCity(e.target.value)} />
          </div>
        </div>
        <div className="grid grid-cols-2 gap-3 items-end">
          <div>
            <label className="text-xs text-slate-500">Role</label>
            <select className={field} value={role} onChange={e => setRole(e.target.value as 'user' | 'admin')}>
              <option value="user">user</option>
              <option value="admin">admin</option>
            </select>
          </div>
          <label className="flex items-center gap-2 text-sm text-slate-700 pb-2">
            <input type="checkbox" checked={is_active} onChange={e => setIsActive(e.target.checked)} />
            Active
          </label>
        </div>
      </div>
      <div className="flex justify-end gap-2 mt-5">
        <Btn tone="ghost" onClick={onClose} disabled={saving}>Cancel</Btn>
        <Btn tone="primary" onClick={save} disabled={saving}>{saving ? 'Saving…' : 'Save changes'}</Btn>
      </div>
    </Modal>
  )
}

import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import { Save, Key } from 'lucide-react'
import ProfileSidebar from '../components/profile/ProfileSidebar'

export default function ProfilePage() {
  const { user, updateUser } = useAuth()
  const [form, setForm] = useState({ full_name: user?.profile?.full_name || '', phone: user?.profile?.phone || '', city: user?.profile?.city || '' })
  const [pwForm, setPwForm] = useState({ current_password: '', new_password: '', confirm_password: '' })
  const [msg, setMsg] = useState('')
  const [pwMsg, setPwMsg] = useState('')
  const [saving, setSaving] = useState(false)

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault(); setSaving(true); setMsg('')
    try {
      const res = await api.put('/auth/profile', form)
      updateUser(res.data.data); setMsg('Profile updated successfully.')
    } catch { setMsg('Failed to update profile.') } finally { setSaving(false) }
  }

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault(); setSaving(true); setPwMsg('')
    try {
      await api.post('/auth/change-password', pwForm)
      setPwMsg('Password changed successfully.'); setPwForm({ current_password: '', new_password: '', confirm_password: '' })
    } catch (err: unknown) {
      const e = err as { response?: { data?: { message?: string } } }
      setPwMsg(e.response?.data?.message || 'Failed to change password.')
    } finally { setSaving(false) }
  }

  return (
    <div>
      <PageHeader title="My Profile & Settings" />
      <div className="grid lg:grid-cols-3 gap-6">
      <ProfileSidebar />
      <div className="lg:col-span-2">
      <div className="card mb-4">
        <h3 className="font-semibold text-gray-900 mb-4">Personal Information</h3>
        {msg && <div className="bg-green-50 text-green-700 rounded-lg p-3 text-sm mb-4">{msg}</div>}
        <form onSubmit={saveProfile} className="space-y-3">
          <div><label className="label">Full Name</label><input className="input-field" value={form.full_name} onChange={e => setForm(f => ({ ...f, full_name: e.target.value }))} /></div>
          <div><label className="label">Email</label><input className="input-field bg-gray-50" value={user?.email} disabled /></div>
          <div><label className="label">Phone</label><input className="input-field" value={form.phone} onChange={e => setForm(f => ({ ...f, phone: e.target.value }))} /></div>
          <div><label className="label">City</label><input className="input-field" value={form.city} onChange={e => setForm(f => ({ ...f, city: e.target.value }))} /></div>
          <button type="submit" disabled={saving} className="btn-primary"><Save size={16} />{saving ? 'Saving...' : 'Save Profile'}</button>
        </form>
      </div>
      <div className="card">
        <h3 className="font-semibold text-gray-900 mb-4">Change Password</h3>
        {pwMsg && <div className={`rounded-lg p-3 text-sm mb-4 ${pwMsg.includes('success') ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>{pwMsg}</div>}
        <form onSubmit={changePassword} className="space-y-3">
          <div><label className="label">Current Password</label><input type="password" className="input-field" value={pwForm.current_password} onChange={e => setPwForm(f => ({ ...f, current_password: e.target.value }))} required /></div>
          <div><label className="label">New Password</label><input type="password" className="input-field" value={pwForm.new_password} onChange={e => setPwForm(f => ({ ...f, new_password: e.target.value }))} required /></div>
          <div><label className="label">Confirm New Password</label><input type="password" className="input-field" value={pwForm.confirm_password} onChange={e => setPwForm(f => ({ ...f, confirm_password: e.target.value }))} required /></div>
          <button type="submit" disabled={saving} className="btn-primary"><Key size={16} />{saving ? 'Saving...' : 'Change Password'}</button>
        </form>
      </div>
    </div>
      </div>
    </div>
  )
}

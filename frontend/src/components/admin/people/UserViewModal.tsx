import { TempPassword } from './TempPassword'
import { Modal, Tag } from '../ui'
import { AdminUserDetail } from './types'
import { Avatar } from './Avatar'

export function UserViewModal({ user, onClose }: { user: AdminUserDetail; onClose: () => void }) {
  const p = user.profile
  return (
    <Modal title="User profile" onClose={onClose} wide>
      <div className="flex items-start gap-4 mb-5">
        <Avatar name={p?.full_name || null} email={user.email} />
        <div>
          <p className="font-semibold text-slate-900">{p?.full_name || '(no name)'}</p>
          <p className="text-sm text-slate-500">{user.email}</p>
          <div className="flex gap-2 mt-1.5">
            <Tag tone="green">{user.role}</Tag>
            <Tag tone={user.is_active ? 'emerald' : 'rose'}>{user.is_active ? 'active' : 'inactive'}</Tag>
          </div>
        </div>
      </div>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-5">
        <Stat label="Predictions" value={user.stats.predictions} />
        <Stat label="Posts" value={user.stats.posts} />
        <Stat label="Points" value={user.stats.points} />
        <Stat label="City" value={p?.city || '–'} />
      </div>
      <div className="text-sm text-slate-600 mb-5 space-y-0.5">
        <p>Phone: {p?.phone || '–'}</p>
        <p>Joined: {new Date(user.created_at).toLocaleDateString()}</p>
        <p>Last prediction: {user.stats.last_prediction ? new Date(user.stats.last_prediction).toLocaleString() : 'never'}</p>
      </div>
      <h4 className="text-sm font-semibold text-slate-800 mb-2">Recent predictions</h4>
      {user.recent_predictions.length === 0 ? (
        <p className="text-sm text-slate-500">No predictions yet.</p>
      ) : (
        <div className="space-y-1.5">
          {user.recent_predictions.map(p => (
            <div key={p.id} className="flex items-center justify-between text-sm bg-slate-50 rounded-lg px-3 py-2">
              <span className="font-medium text-slate-800 capitalize">{p.predicted_category}</span>
              <span className="text-slate-500">{p.confidence}%</span>
              <span className="text-slate-400 text-xs">{p.source}</span>
              <span className="text-slate-400 text-xs">{new Date(p.created_at).toLocaleDateString()}</span>
            </div>
          ))}
        </div>
      )}
      {user.role !== 'admin' && <TempPassword userId={user.id} />}
    </Modal>
  )
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-slate-50 rounded-lg px-3 py-2">
      <p className="text-xs text-slate-500">{label}</p>
      <p className="font-semibold text-slate-900">{value}</p>
    </div>
  )
}

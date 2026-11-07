/* History table for AdminBroadcast. */
import { Empty } from '../ui'

export interface HistoryItem { id: number; created_at: string; title: string; city: string | null; recipients: number; delivered: number }

export function BroadcastHistory({ history }: { history: HistoryItem[] }) {
  if (history.length === 0) return <Empty>No broadcasts sent yet.</Empty>
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="text-left text-xs uppercase tracking-wide text-slate-500 border-b border-slate-100">
          <th className="py-2 pr-3">Time</th>
          <th className="py-2 pr-3">Title</th>
          <th className="py-2 pr-3">Audience</th>
          <th className="py-2 pr-3">Recipients</th>
          <th className="py-2 pr-3">Delivered</th>
        </tr>
      </thead>
      <tbody>
        {history.map(h => (
          <tr key={h.id} className="border-b border-slate-50">
            <td className="py-2 pr-3 whitespace-nowrap text-slate-600">{new Date(h.created_at).toLocaleString()}</td>
            <td className="py-2 pr-3 text-slate-800">{h.title}</td>
            <td className="py-2 pr-3 text-slate-600">{h.city || 'All users'}</td>
            <td className="py-2 pr-3 text-slate-600">{h.recipients}</td>
            <td className="py-2 pr-3 text-slate-600">{h.delivered}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

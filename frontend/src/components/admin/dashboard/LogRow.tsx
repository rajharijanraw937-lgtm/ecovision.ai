/* Expandable row for AdminLogs. */
import { Fragment } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { Tag } from '../ui'

export interface LogItem {
  id: number
  user_id: number | null
  user_email: string | null
  action: string
  resource_type: string | null
  resource_id: number | null
  details: Record<string, unknown> | null
  ip_address: string | null
  created_at: string
}

export function LogRow({ item, expanded, onToggle }: { item: LogItem; expanded: boolean; onToggle: () => void }) {
  const it = item
  return (
    <Fragment>
      <tr className="border-b border-slate-50 hover:bg-slate-50 cursor-pointer" onClick={onToggle}>
        <td className="py-2 pr-3 text-slate-400">{expanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />}</td>
        <td className="py-2 pr-3 whitespace-nowrap text-slate-600">{new Date(it.created_at).toLocaleString()}</td>
        <td className="py-2 pr-3 text-slate-700">{it.user_email || 'system'}</td>
        <td className="py-2 pr-3"><Tag tone={it.action === 'system_error' ? 'rose' : 'green'}>{it.action}</Tag></td>
        <td className="py-2 pr-3 text-slate-600">{it.resource_type ? `${it.resource_type}${it.resource_id != null ? ` #${it.resource_id}` : ''}` : '—'}</td>
        <td className="py-2 pr-3 text-slate-500">{it.ip_address || '—'}</td>
      </tr>
      {expanded && (
        <tr className="bg-slate-50">
          <td colSpan={6} className="px-3 pb-3">
            {it.action === 'system_error' ? (
              <div className="text-xs">
                <p className="text-rose-700 font-medium mb-1">{(it.details?.error as string) || 'Unknown error'}</p>
                <pre className="bg-slate-900 text-slate-100 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap">{(it.details?.trace as string) || 'No trace available.'}</pre>
              </div>
            ) : (
              <pre className="bg-slate-900 text-slate-100 rounded-lg p-3 overflow-x-auto text-xs whitespace-pre-wrap">
                {it.details ? JSON.stringify(it.details, null, 2) : 'No details.'}
              </pre>
            )}
          </td>
        </tr>
      )}
    </Fragment>
  )
}

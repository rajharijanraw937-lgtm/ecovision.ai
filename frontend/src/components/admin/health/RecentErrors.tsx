import { Link } from 'react-router-dom'
import { Panel, Empty } from '../ui'
import { HealthCheck } from './types'

export default function RecentErrors({ check }: { check: HealthCheck | undefined }) {
  const latest = check?.latest || []
  return (
    <Panel title="Recent server errors" action={<Link to="/admin/logs?kind=error" className="text-sm text-green-700 hover:underline">View all logs</Link>}>
      {latest.length === 0 ? (
        <Empty>No system errors recorded.</Empty>
      ) : (
        <ul className="divide-y divide-slate-100">
          {latest.map((e, i) => (
            <li key={i} className="py-2 text-sm">
              <span className="text-slate-400">{new Date(e.time).toLocaleString()}</span>
              {e.path && <span className="ml-2 text-slate-600 font-mono">{e.path}</span>}
              {e.error && <p className="text-rose-700 mt-0.5 truncate">{e.error}</p>}
            </li>
          ))}
        </ul>
      )}
    </Panel>
  )
}

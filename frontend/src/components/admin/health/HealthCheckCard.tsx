import { LucideIcon } from 'lucide-react'
import { Tag } from '../ui'
import { HealthCheck } from './types'

const ICONS: Record<HealthCheck['status'], { tone: 'green' | 'amber' | 'rose' | 'slate'; label: string }> = {
  ok: { tone: 'green', label: 'OK' },
  degraded: { tone: 'amber', label: 'Degraded' },
  down: { tone: 'rose', label: 'Down' },
  not_configured: { tone: 'slate', label: 'Not configured' },
}

export default function HealthCheckCard({ check, icon: Icon }: { check: HealthCheck; icon: LucideIcon }) {
  const { tone, label } = ICONS[check.status]
  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 flex flex-col gap-2">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <Icon size={18} className="text-slate-400 shrink-0" />
          <h4 className="font-semibold text-slate-800 truncate">{check.name}</h4>
        </div>
        <Tag tone={tone === 'green' ? 'green' : tone === 'amber' ? 'amber' : tone === 'rose' ? 'rose' : 'slate'}>{label}</Tag>
      </div>
      <p className="text-sm text-slate-600">{check.detail}</p>
      {check.latency_ms != null && <p className="text-xs text-slate-400">{check.latency_ms} ms</p>}
    </div>
  )
}

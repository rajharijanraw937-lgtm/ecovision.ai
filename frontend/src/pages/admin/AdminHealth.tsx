import { Link } from 'react-router-dom'
import { useCallback, useEffect, useState } from 'react'
import { Activity, Database, FileCode2, Cpu, ShieldAlert, SlidersHorizontal, MapPin, Bell, HardDrive, AlertTriangle, Satellite, Globe, LucideIcon } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Btn, Notice, useNotice, errText } from '../../components/admin/ui'
import HealthCheckCard from '../../components/admin/health/HealthCheckCard'
import RecentErrors from '../../components/admin/health/RecentErrors'
import { HealthResponse } from '../../components/admin/health/types'

const ICONS: Record<string, LucideIcon> = {
  api: Activity, database: Database, model_file: FileCode2, model_loaded: Cpu, ood_detector: ShieldAlert,
  thresholds: SlidersHorizontal, google_places: MapPin, web_push: Bell, uploads_storage: HardDrive,
  recent_errors: AlertTriangle, inference_test: Cpu, overpass: Satellite, nominatim: Globe,
}

export default function AdminHealth() {
  const [data, setData] = useState<HealthResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [deepLoading, setDeepLoading] = useState(false)
  const notice = useNotice()

  const load = useCallback(async (deep: boolean) => {
    deep ? setDeepLoading(true) : setLoading(true)
    notice.clear()
    try {
      const res = await api.get<{ data: HealthResponse }>('/admin/health', { params: deep ? { deep: 1 } : {}, timeout: deep ? 180000 : 30000 })  // deep check waits on public map servers
      setData(res.data.data)
    } catch (e) {
      notice.fail(errText(e, 'Failed to load system health.'))
    } finally {
      setLoading(false)
      setDeepLoading(false)
    }
  }, [])

  useEffect(() => { load(false) }, [load])

  const failing = (data?.checks || []).filter(c => c.status === 'down' || c.status === 'degraded')
  const bannerTone = data?.overall === 'ok' ? 'ok' : data?.overall === 'down' ? 'down' : 'degraded'
  const recentErrors = data?.checks.find(c => c.key === 'recent_errors')

  return (
    <div>
      <PageTitle
        title="System Health"
        subtitle="Live status of the AI pipeline, database and third-party services"
        action={
          <div className="flex gap-2">
            <Link to="/admin/logs" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium border border-slate-300 bg-white hover:bg-green-50 text-slate-700">Audit logs</Link>
            <Btn tone="ghost" onClick={() => load(false)} disabled={loading}>{loading ? 'Refreshing…' : 'Refresh'}</Btn>
            <Btn tone="primary" onClick={() => load(true)} disabled={deepLoading}>
              {deepLoading ? 'Running deep check…' : 'Run deep check (inference + external APIs)'}
            </Btn>
          </div>
        }
      />
      <Notice msg={notice.msg} />

      {data && (
        <div className={`rounded-2xl px-5 py-3 mb-6 text-sm font-medium border ${
          bannerTone === 'ok' ? 'bg-green-50 text-green-800 border-green-200'
            : bannerTone === 'down' ? 'bg-rose-50 text-rose-800 border-rose-200'
            : 'bg-amber-50 text-amber-800 border-amber-200'
        }`}>
          {bannerTone === 'ok'
            ? 'All core systems OK.'
            : `Attention needed: ${failing.map(c => c.name).join(', ')}.`}
        </div>
      )}

      {loading && !data ? (
        <p className="text-sm text-slate-500">Loading…</p>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
            {(data?.checks || []).filter(c => c.key !== 'recent_errors').map(c => (
              <HealthCheckCard key={c.key} check={c} icon={ICONS[c.key] || Activity} />
            ))}
          </div>
          <RecentErrors check={recentErrors} />
        </>
      )}
    </div>
  )
}

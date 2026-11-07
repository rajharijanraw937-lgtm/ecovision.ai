import { useCallback, useEffect, useState } from 'react'
import { RefreshCw, CalendarDays, Recycle, TreePine, Trees } from 'lucide-react'
import api from '../../services/api'
import { Notice, useNotice, errText } from '../../components/admin/ui'
import { ActivityItem } from '../../components/admin/dashboard/sections'
import AdminKpis, { Kpis } from '../../components/admin/home/AdminKpis'
import { PredictionActivity, NeedsAttention } from '../../components/admin/home/ActivityAndAttention'
import ModelPerformance, { ModelInfo } from '../../components/admin/home/ModelPerformance'
import { RecentActivity, SystemHealth, AdminActions } from '../../components/admin/home/ActivityHealthActions'
import { CategoryBreakdown } from '../../components/dashboard/home/HomeCharts'

type Day = { date: string; count: number }
interface Overview {
  kpis: Kpis
  queues: { pending_places: number; open_reports: number; new_corrections: number }
  series: { predictions_30d: Day[]; uncertain_30d: Day[]; categories_30d: { category: string; count: number }[] }
  health: { model: ModelInfo | null; google_places_configured: boolean; push_devices: number; errors_7d: number }
  recent_activity: ActivityItem[]
}

export default function AdminDashboard() {
  const notice = useNotice()
  const [data, setData] = useState<Overview | null>(null)
  const [models, setModels] = useState<(ModelInfo & { is_active: boolean })[]>([])
  const [loading, setLoading] = useState(true)
  const [exporting, setExporting] = useState(false)

  const load = useCallback(async () => {
    setLoading(true); notice.clear()
    try {
      const [o, m] = await Promise.all([api.get('/admin/overview'), api.get('/admin/model')])
      setData(o.data.data); setModels(m.data.data.versions)
    } catch (e) { notice.fail(errText(e, 'Failed to load the dashboard.')) } finally { setLoading(false) }
  }, [])
  useEffect(() => { load() }, [load])

  const exportCsv = async () => {
    setExporting(true)
    try {
      const r = await api.get('/admin/export/predictions.csv', { params: { days: 30 }, responseType: 'blob' })
      const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(r.data), download: 'ecovision_predictions_30d.csv' })
      a.click(); URL.revokeObjectURL(a.href)
      notice.ok('Report downloaded: every prediction from the last 30 days.')
    } catch (e) { notice.fail(errText(e, 'Export failed.')) } finally { setExporting(false) }
  }

  const activeIdx = models.findIndex(m => m.is_active)
  const catTotal = data?.series.categories_30d.reduce((s, c) => s + c.count, 0) ?? 0
  return (
    <div className="space-y-5">
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-white via-white to-green-50 border border-green-100 px-6 py-5 flex flex-wrap items-center gap-4">
        <div className="relative z-10">
          <h1 className="text-3xl font-extrabold text-green-950">Admin Dashboard</h1>
          <p className="text-gray-600">Platform management, AI monitoring and recycling operations</p>
        </div>
        <div aria-hidden className="hidden xl:block absolute right-72 bottom-0 w-64 h-full pointer-events-none">
          <div className="absolute bottom-0 inset-x-0 h-8 rounded-t-[100%] bg-gradient-to-t from-green-300 to-green-200" />
          <TreePine className="absolute bottom-5 left-4 text-green-600" size={30} /><Trees className="absolute bottom-5 left-16 text-green-500" size={28} />
          <div className="absolute bottom-5 left-1/2 -translate-x-1/2 bg-green-600 rounded-xl p-2 shadow-lg"><Recycle className="text-white" size={26} /></div>
          <TreePine className="absolute bottom-5 right-6 text-green-600" size={26} />
        </div>
        <div className="relative z-10 ml-auto flex items-center gap-2">
          <span className="flex items-center gap-2 rounded-xl border bg-white px-3 py-2 text-sm font-medium" title="Charts and rates cover the last 30 days"><CalendarDays size={16} />Last 30 Days</span>
          <button onClick={load} disabled={loading} className="flex items-center gap-2 rounded-xl border bg-white px-3 py-2 text-sm font-medium hover:bg-green-50"><RefreshCw size={16} className={loading ? 'animate-spin' : ''} />Refresh</button>
        </div>
      </div>
      <Notice msg={notice.msg} />
      {!data ? loading && <p className="text-gray-500">Loading…</p> : (
        <>
          <AdminKpis k={data.kpis} model={data.health.model} />
          <div className="grid xl:grid-cols-[1.3fr_1.1fr_1fr] gap-5">
            <PredictionActivity total={data.series.predictions_30d} uncertain={data.series.uncertain_30d} />
            <CategoryBreakdown byCategory={data.series.categories_30d} total={catTotal} title="Waste Category Distribution" period="30 days" />
            <NeedsAttention q={data.queues} placesConfigured={data.health.google_places_configured} />
          </div>
          <div className="grid xl:grid-cols-3 gap-5">
            <ModelPerformance active={activeIdx >= 0 ? models[activeIdx] : null} previous={activeIdx >= 0 ? models[activeIdx + 1] ?? null : null} />
            <RecentActivity items={data.recent_activity} />
            <SystemHealth modelOk={!!data.health.model} placesOk={data.health.google_places_configured} pushDevices={data.health.push_devices} errors7d={data.health.errors_7d} />
          </div>
          <AdminActions onExport={exportCsv} exporting={exporting} />
        </>
      )}
    </div>
  )
}

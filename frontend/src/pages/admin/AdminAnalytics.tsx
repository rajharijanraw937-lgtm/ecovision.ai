import { useCallback, useEffect, useState } from 'react'
import { Download } from 'lucide-react'
import api from '../../services/api'
import { PageTitle, Notice, useNotice, errText, Btn } from '../../components/admin/ui'
import Controls, { quickRange } from '../../components/admin/analytics/Controls'
import KpiRow from '../../components/admin/analytics/KpiRow'
import { PredictionsChart, SignupsChart, RecycledChart } from '../../components/admin/analytics/SeriesCharts'
import { TopCategoriesChart, SourcesChart } from '../../components/admin/analytics/BreakdownCharts'
import ModelEvalCard from '../../components/admin/analytics/ModelEvalCard'
import ImpactCard from '../../components/admin/analytics/ImpactCard'
import { AnalyticsData, RangeParams } from '../../components/admin/analytics/types'

function downloadBlob(data: Blob, filename: string) {
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(data), download: filename })
  a.click(); URL.revokeObjectURL(a.href)
}

export default function AdminAnalytics() {
  const notice = useNotice()
  const [params, setParams] = useState<RangeParams>({ ...quickRange(30), granularity: 'day' })
  const [data, setData] = useState<AnalyticsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [exporting, setExporting] = useState<string | null>(null)

  const load = useCallback(async (p: RangeParams) => {
    setLoading(true); notice.clear()
    try {
      const r = await api.get('/admin/analytics', { params: p })
      setData(r.data.data)
    } catch (e) { notice.fail(errText(e, 'Failed to load analytics.')); setData(null) } finally { setLoading(false) }
  }, [])

  useEffect(() => { load(params) }, [load])

  const exportCsv = async (which: 'predictions' | 'analytics') => {
    setExporting(which)
    try {
      const url = which === 'predictions' ? '/admin/export/predictions.csv' : '/admin/export/analytics.csv'
      const r = await api.get(url, { params, responseType: 'blob' })
      downloadBlob(r.data, `ecovision_${which}_${params.from}_${params.to}.csv`)
      notice.ok('Report downloaded.')
    } catch (e) { notice.fail(errText(e, 'Export failed.')) } finally { setExporting(null) }
  }

  return (
    <div className="space-y-5">
      <PageTitle title="Analytics & Reports" subtitle="Platform activity, environmental impact and model performance — all computed from recorded data." />
      <Notice msg={notice.msg} />
      <Controls params={params} onChange={setParams} onApply={() => load(params)} loading={loading} />

      {!data ? (
        loading ? <p className="text-slate-500">Loading…</p> : <p className="text-slate-500">No data available.</p>
      ) : (
        <>
          <KpiRow totals={data.totals} activeUsers={data.active_users} co2eKg={data.impact.co2e_kg} />
          <div className="grid xl:grid-cols-2 gap-5">
            <PredictionsChart series={data.series} />
            <SignupsChart series={data.series} />
          </div>
          <div className="grid xl:grid-cols-2 gap-5">
            <RecycledChart series={data.series} />
            <SourcesChart sources={data.sources} />
          </div>
          <TopCategoriesChart categories={data.top_categories} />
          <div className="grid xl:grid-cols-2 gap-5">
            <ImpactCard impact={data.impact} />
            <ModelEvalCard evalData={data.model_evaluation} />
          </div>
          <div className="flex flex-wrap gap-3">
            <Btn tone="ghost" onClick={() => exportCsv('predictions')} disabled={exporting !== null}>
              <Download size={16} />{exporting === 'predictions' ? 'Exporting…' : 'Export predictions CSV'}
            </Btn>
            <Btn tone="ghost" onClick={() => exportCsv('analytics')} disabled={exporting !== null}>
              <Download size={16} />{exporting === 'analytics' ? 'Exporting…' : 'Export analytics CSV'}
            </Btn>
          </div>
        </>
      )}
    </div>
  )
}

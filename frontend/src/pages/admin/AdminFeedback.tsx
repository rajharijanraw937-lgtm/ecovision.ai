import { useEffect, useState } from 'react'
import api from '../../services/api'
import { PageTitle, Panel, Notice, useNotice, errText, Pager, Empty } from '../../components/admin/ui'
import { ConfusionPanel } from '../../components/admin/feedback/ConfusionPanel'
import { DatasetSummaryPanel } from '../../components/admin/feedback/DatasetSummaryPanel'
import { FeedbackRow } from '../../components/admin/feedback/FeedbackRow'
import { Confusion, DatasetSummary, FeedbackItem } from '../../components/admin/feedback/types'

export default function AdminFeedback() {
  const [tab, setTab] = useState<'new' | 'approved' | 'rejected' | 'all'>('new')
  const [items, setItems] = useState<FeedbackItem[]>([])
  const [confusions, setConfusions] = useState<Confusion[]>([])
  const [summary, setSummary] = useState<DatasetSummary | null>(null)
  const [pages, setPages] = useState(1)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<number | null>(null)
  const n = useNotice()

  const load = () => {
    setLoading(true)
    const params = new URLSearchParams({ page: String(page) })
    if (tab !== 'all') params.set('status', tab)
    api.get(`/feedback/admin?${params}`)
      .then(r => { setItems(r.data.data.items); setConfusions(r.data.data.confusions || []); setPages(r.data.data.pages) })
      .catch(() => n.fail('Could not load corrections.'))
      .finally(() => setLoading(false))
  }
  const loadSummary = () => { api.get('/feedback/admin/dataset-summary').then(r => setSummary(r.data.data)).catch(() => {}) }

  useEffect(load, [tab, page])
  useEffect(loadSummary, [])

  const approve = async (f: FeedbackItem) => {
    setBusy(f.id); n.clear()
    try { await api.post(`/feedback/admin/${f.id}/review`, { decision: 'approve' }); n.ok('Correction approved — the user has been notified.'); load() }
    catch (e) { n.fail(errText(e, 'Could not approve correction.')) } finally { setBusy(null) }
  }

  const reject = async (f: FeedbackItem, note: string) => {
    setBusy(f.id); n.clear()
    try { await api.post(`/feedback/admin/${f.id}/review`, { decision: 'reject', note }); n.ok('Correction rejected — the user has been notified.'); load() }
    catch (e) { n.fail(errText(e, 'Could not reject correction.')) } finally { setBusy(null) }
  }

  const addToDataset = async (f: FeedbackItem) => {
    setBusy(f.id); n.clear()
    try { await api.post(`/feedback/admin/${f.id}/dataset`); n.ok('Added to curated dataset.'); load(); loadSummary() }
    catch (e) { n.fail(errText(e, 'Could not add to dataset.')) } finally { setBusy(null) }
  }

  return (
    <div>
      <PageTitle title="User corrections" subtitle="Where users say the AI was wrong — review, and curate approved ones for a future retraining" />
      <Notice msg={n.msg} />
      <ConfusionPanel confusions={confusions} />
      <DatasetSummaryPanel summary={summary} />
      <Panel>
        <div className="flex gap-2 mb-4">
          {(['new', 'approved', 'rejected', 'all'] as const).map(t => (
            <button key={t} onClick={() => { setTab(t); setPage(1) }} className={`px-3 py-1.5 rounded-full text-xs font-medium capitalize ${tab === t ? 'bg-green-600 text-white' : 'bg-slate-100 text-slate-700'}`}>{t}</button>
          ))}
        </div>
        {loading ? <Empty>Loading…</Empty> : items.length === 0 ? <Empty>No corrections here.</Empty> : (
          <div className="space-y-2">
            {items.map(f => (
              <FeedbackRow key={f.id} f={f} busy={busy === f.id} onApprove={approve} onReject={reject} onAddToDataset={addToDataset} />
            ))}
          </div>
        )}
        <Pager page={page} pages={pages} onPage={setPage} />
      </Panel>
    </div>
  )
}

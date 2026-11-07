import { useSearchParams } from 'react-router-dom'
import PageHeader from '../components/shared/PageHeader'
import RecyclingLog from '../components/myrecycling/RecyclingLog'
import GoalsPanel from '../components/myrecycling/GoalsPanel'
import CorrectionsPanel from '../components/myrecycling/CorrectionsPanel'
import ReportPanel from '../components/myrecycling/ReportPanel'

const TABS = { log: ['Recycling Log', RecyclingLog], goals: ['Goals', GoalsPanel], corrections: ['AI Corrections', CorrectionsPanel], report: ['Monthly Report', ReportPanel] } as const
type Tab = keyof typeof TABS

/** My Recycling: what I actually recycled, my monthly goals, my AI corrections and a downloadable monthly report. */
export default function MyRecycling() {
  const [params, setParams] = useSearchParams()
  const tab = (params.get('tab') as Tab) in TABS ? params.get('tab') as Tab : 'log'
  const Panel = TABS[tab][1]
  return (
    <div>
      <PageHeader title="My Recycling" subtitle="Log what you recycled, track monthly goals, follow your AI corrections and download your report" />
      <div role="tablist" className="flex flex-wrap gap-2 mb-4">
        {(Object.keys(TABS) as Tab[]).map(k => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => setParams({ tab: k })}
            className={`px-4 py-2 rounded-full text-sm font-semibold ${tab === k ? 'bg-green-700 text-white' : 'bg-white border border-gray-200 text-gray-700 hover:bg-green-50'}`}>{TABS[k][0]}</button>))}
      </div>
      <Panel />
    </div>
  )
}
